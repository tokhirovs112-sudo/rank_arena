"""RankArena: leaderboard, rank-based competitions, rank awards and penalties.

Runs on Cloudflare Python Workers (FastAPI + D1). Locally it runs on any ASGI
server with a sqlite file (see README).
"""

from __future__ import annotations

import os
from typing import Any
from urllib.parse import parse_qs, quote

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from jinja2 import DictLoader, Environment, select_autoescape

from . import auth
from .db import D1Database
from .i18n import DEFAULT_LANG, LANGUAGES, translator
from .templates import TEMPLATES

STATUSES = ("upcoming", "live", "ended")
MAX_POINTS = 100_000

jinja = Environment(loader=DictLoader(TEMPLATES), autoescape=select_autoescape(default=True))


# ---------------------------------------------------------------- helpers

def _env_value(request: Request, key: str) -> str:
    env = request.scope.get("env")
    if env is not None:
        try:
            value = getattr(env, key, None)
        except Exception:  # noqa: BLE001 - JS proxy may raise for missing keys
            value = None
        if value is not None and str(value) not in ("undefined", "null", ""):
            return str(value)
    return os.environ.get(key, "")


def get_db(request: Request):
    env = request.scope.get("env")
    if env is not None and getattr(env, "DB", None) is not None:
        return D1Database(env.DB)
    return request.app.state.local_db


def get_lang(request: Request) -> str:
    lang = request.cookies.get("lang", "")
    return lang if lang in LANGUAGES else DEFAULT_LANG


def is_admin(request: Request) -> bool:
    return auth.verify_token(_env_value(request, "SECRET_KEY"), request.cookies.get(auth.COOKIE_NAME))


async def read_form(request: Request) -> dict[str, str]:
    body = (await request.body()).decode("utf-8", errors="replace")
    return {k: v[0].strip() for k, v in parse_qs(body, keep_blank_values=True).items()}


def to_int(value: Any, default: int = 0) -> int:
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return default


def redirect(path: str, msg: str = "", err: str = "") -> RedirectResponse:
    sep = "&" if "?" in path else "?"
    if msg:
        path += f"{sep}msg={quote(msg)}"
    elif err:
        path += f"{sep}err={quote(err)}"
    return RedirectResponse(path, status_code=303)


def safe_next(path: str) -> str:
    return path if path.startswith("/") and not path.startswith("//") else "/"


def render(request: Request, name: str, status_code: int = 200, **ctx: Any) -> HTMLResponse:
    lang = get_lang(request)
    t = translator(lang)
    flash, flash_kind = "", ""
    if request.query_params.get("msg"):
        flash, flash_kind = t(request.query_params["msg"]), "ok"
    elif request.query_params.get("err"):
        flash, flash_kind = t(request.query_params["err"]), "error"
    current = request.url.path
    theme = request.cookies.get("theme", "light")
    html = jinja.get_template(name).render(
        t=t,
        lang=lang,
        languages=LANGUAGES,
        theme=theme if theme in ("dark", "light") else "light",
        is_admin=is_admin(request),
        current_path=current,
        flash=flash,
        flash_kind=flash_kind,
        **ctx,
    )
    return HTMLResponse(html, status_code=status_code)


def range_label(comp: dict, t) -> str:
    lo, hi = comp["min_rank"], comp["max_rank"]
    if not lo and not hi:
        return t("any_rank")
    if not hi:
        return f"{lo}+"
    return f"{lo}–{hi}"


# ---------------------------------------------------------------- data access

EVENT_SELECT = """
SELECT e.id, e.delta, e.kind, e.reason, e.created_at,
       p.name AS participant_name, c.name AS competition_name
FROM rank_events e
JOIN participants p ON p.id = e.participant_id
LEFT JOIN competitions c ON c.id = e.competition_id
"""


async def recent_events(db, limit: int = 10, participant_id: int = 0, competition_id: int = 0) -> list[dict]:
    if participant_id:
        return await db.all(EVENT_SELECT + " WHERE e.participant_id = ? ORDER BY e.id DESC LIMIT ?", participant_id, limit)
    if competition_id:
        return await db.all(EVENT_SELECT + " WHERE e.competition_id = ? ORDER BY e.id DESC LIMIT ?", competition_id, limit)
    return await db.all(EVENT_SELECT + " ORDER BY e.id DESC LIMIT ?", limit)


async def list_competitions(db, t) -> list[dict]:
    comps = await db.all(
        """
        SELECT c.*, (SELECT COUNT(*) FROM competition_entries ce WHERE ce.competition_id = c.id) AS entry_count
        FROM competitions c
        ORDER BY CASE c.status WHEN 'live' THEN 0 WHEN 'upcoming' THEN 1 ELSE 2 END, c.id DESC
        """
    )
    for c in comps:
        c["range_label"] = range_label(c, t)
        c["starts_at"] = (c.get("starts_at") or "").replace("T", " ")
    return comps


async def apply_rank_change(db, participant_id: int, delta: int, kind: str, reason: str, competition_id: int = 0) -> int:
    """Record a rank change and update the participant. Rank never drops below 0.

    Returns the delta actually applied.
    """
    person = await db.first("SELECT rank FROM participants WHERE id = ?", participant_id)
    if person is None:
        raise LookupError("participant")
    if person["rank"] + delta < 0:
        delta = -person["rank"]
    await db.run(
        "INSERT INTO rank_events (participant_id, delta, kind, reason, competition_id) VALUES (?, ?, ?, ?, NULLIF(?, 0))",
        participant_id, delta, kind, reason[:200], competition_id,
    )
    await db.run("UPDATE participants SET rank = rank + ? WHERE id = ?", delta, participant_id)
    return delta


async def get_setting(db, key: str) -> str:
    row = await db.first("SELECT value FROM settings WHERE key = ?", key)
    return row["value"] if row else ""


async def set_setting(db, key: str, value: str) -> None:
    await db.run(
        "INSERT INTO settings (key, value, updated_at) VALUES (?, ?, datetime('now')) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at",
        key, value,
    )


# ---------------------------------------------------------------- app

def create_app(local_db=None) -> FastAPI:
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    app.state.local_db = local_db

    # -------- public pages

    @app.get("/", response_class=HTMLResponse)
    async def leaderboard(request: Request):
        db = get_db(request)
        t = translator(get_lang(request))
        view = request.query_params.get("view", "all")
        comp_id = to_int(request.query_params.get("comp"))
        if view == "comp" and not comp_id:
            view = "all"

        if view == "comp":
            rows = await db.all(
                """
                SELECT p.id, p.name, p.rank, SUM(e.delta) AS points
                FROM rank_events e JOIN participants p ON p.id = e.participant_id
                WHERE e.competition_id = ?
                GROUP BY p.id, p.name, p.rank
                ORDER BY points DESC, p.rank DESC LIMIT 200
                """,
                comp_id,
            )
            subtitle = t("lb_sub_comp")
        elif view == "month":
            rows = await db.all(
                """
                SELECT p.id, p.name, p.rank, SUM(e.delta) AS points
                FROM rank_events e JOIN participants p ON p.id = e.participant_id
                WHERE e.kind != 'start' AND e.created_at >= datetime('now', '-30 days')
                GROUP BY p.id, p.name, p.rank
                ORDER BY points DESC, p.rank DESC LIMIT 200
                """
            )
            subtitle = t("lb_sub_month")
        else:
            view = "all"
            rows = await db.all(
                """
                SELECT p.id, p.name, p.rank,
                  (SELECT COUNT(*) FROM competition_entries ce WHERE ce.participant_id = p.id) AS contests,
                  (SELECT COALESCE(SUM(delta), 0) FROM rank_events e
                     WHERE e.participant_id = p.id AND e.kind = 'penalty') AS penalties,
                  (SELECT COALESCE(SUM(delta), 0) FROM rank_events e
                     WHERE e.participant_id = p.id AND e.kind != 'start'
                       AND e.created_at >= datetime('now', '-30 days')) AS change
                FROM participants p
                ORDER BY p.rank DESC, p.name ASC LIMIT 200
                """
            )
            subtitle = t("lb_sub")

        competitions = await list_competitions(db, t)
        all_participants = await db.all("SELECT id, name, rank FROM participants ORDER BY name") if is_admin(request) else []
        return render(
            request, "leaderboard.html",
            section="leaderboard", view=view, comp_id=comp_id, rows=rows, subtitle=subtitle,
            competitions=competitions, events=await recent_events(db, 8), all_participants=all_participants,
        )

    @app.get("/competitions", response_class=HTMLResponse)
    async def competitions_page(request: Request):
        db = get_db(request)
        t = translator(get_lang(request))
        return render(request, "competitions.html", section="competitions", competitions=await list_competitions(db, t))

    @app.get("/competitions/{comp_id}", response_class=HTMLResponse)
    async def competition_page(request: Request, comp_id: int):
        db = get_db(request)
        t = translator(get_lang(request))
        comp = await db.first("SELECT * FROM competitions WHERE id = ?", comp_id)
        if comp is None:
            return render(request, "404.html", status_code=404, section="")
        comp["range_label"] = range_label(comp, t)
        comp["starts_at"] = (comp.get("starts_at") or "").replace("T", " ")
        entries = await db.all(
            """
            SELECT ce.participant_id, ce.place, p.name, p.rank,
              (SELECT COALESCE(SUM(delta), 0) FROM rank_events e
                 WHERE e.participant_id = ce.participant_id AND e.competition_id = ce.competition_id) AS points
            FROM competition_entries ce JOIN participants p ON p.id = ce.participant_id
            WHERE ce.competition_id = ?
            ORDER BY CASE WHEN ce.place = 0 THEN 1 ELSE 0 END, ce.place, p.rank DESC
            """,
            comp_id,
        )
        eligible = []
        if is_admin(request):
            eligible = await db.all(
                """
                SELECT id, name, rank FROM participants
                WHERE rank >= ? AND (? = 0 OR rank <= ?)
                  AND id NOT IN (SELECT participant_id FROM competition_entries WHERE competition_id = ?)
                ORDER BY rank DESC
                """,
                comp["min_rank"], comp["max_rank"], comp["max_rank"], comp_id,
            )
        return render(
            request, "competition.html", section="competitions", comp=comp, entries=entries,
            eligible=eligible, events=await recent_events(db, 20, competition_id=comp_id),
        )

    @app.get("/history", response_class=HTMLResponse)
    async def history_page(request: Request):
        db = get_db(request)
        pid = to_int(request.query_params.get("participant"))
        return render(
            request, "history.html", section="history", participant_id=pid,
            events=await recent_events(db, 200, participant_id=pid),
            all_participants=await db.all("SELECT id, name FROM participants ORDER BY name"),
        )

    # -------- language

    @app.get("/lang")
    async def set_lang(request: Request):
        code = request.query_params.get("code", DEFAULT_LANG)
        resp = RedirectResponse(safe_next(request.query_params.get("next", "/")), status_code=303)
        if code in LANGUAGES:
            resp.set_cookie("lang", code, max_age=365 * 24 * 3600, samesite="lax")
        return resp

    # -------- auth

    @app.get("/login", response_class=HTMLResponse)
    async def login_page(request: Request):
        return render(request, "login.html", section="", error="")

    @app.post("/login")
    async def login(request: Request):
        t = translator(get_lang(request))
        db = get_db(request)
        form = await read_form(request)
        given = form.get("password", "")
        secret = _env_value(request, "SECRET_KEY")
        stored = await get_setting(db, "admin_password_hash")
        one_time = await get_setting(db, "one_time_password_hash")
        env_password = _env_value(request, "ADMIN_PASSWORD")
        if not secret or not (stored or one_time or env_password):
            return render(request, "login.html", section="", error=t("not_configured"), status_code=500)

        next_path = "/"
        if stored and auth.verify_password(stored, given):
            pass
        elif one_time and auth.verify_password(one_time, given):
            # single use: burn it, then make the admin choose a real password
            await db.run("DELETE FROM settings WHERE key = 'one_time_password_hash'")
            next_path = "/admin/password?first=1"
        elif env_password and auth.check_password(env_password, given):
            pass
        else:
            return render(request, "login.html", section="", error=t("wrong_password"), status_code=401)

        resp = RedirectResponse(next_path, status_code=303)
        resp.set_cookie(
            auth.COOKIE_NAME, auth.make_token(secret), max_age=auth.SESSION_SECONDS,
            httponly=True, samesite="lax", secure=request.url.scheme == "https",
        )
        return resp

    @app.get("/admin/password", response_class=HTMLResponse)
    async def password_page(request: Request):
        if not is_admin(request):
            return RedirectResponse("/login", status_code=303)
        return render(request, "password.html", section="", error="", first=request.query_params.get("first") == "1")

    @app.post("/admin/password")
    async def change_password(request: Request):
        if not is_admin(request):
            return RedirectResponse("/login", status_code=303)
        t = translator(get_lang(request))
        form = await read_form(request)
        new, confirm = form.get("new_password", ""), form.get("confirm_password", "")
        first = form.get("first") == "1"
        error = ""
        if len(new) < 8:
            error = t("err_pw_short")
        elif new != confirm:
            error = t("err_pw_match")
        if error:
            return render(request, "password.html", section="", error=error, first=first, status_code=400)
        await set_setting(get_db(request), "admin_password_hash", auth.hash_password(new))
        return redirect("/", msg="pw_changed")

    @app.post("/logout")
    async def logout():
        resp = RedirectResponse("/", status_code=303)
        resp.delete_cookie(auth.COOKIE_NAME)
        return resp

    # -------- admin actions

    @app.post("/admin/participants")
    async def add_participant(request: Request):
        if not is_admin(request):
            return RedirectResponse("/login", status_code=303)
        db = get_db(request)
        form = await read_form(request)
        name = form.get("name", "")[:80]
        start = max(0, min(to_int(form.get("rank"), 1000), MAX_POINTS))
        if not name:
            return redirect("/", err="err_name")
        pid = await db.run("INSERT INTO participants (name, rank) VALUES (?, 0)", name)
        await apply_rank_change(db, pid, start, "start", "")
        return redirect("/", msg="msg_saved")

    @app.post("/admin/rank")
    async def adjust_rank(request: Request):
        if not is_admin(request):
            return RedirectResponse("/login", status_code=303)
        db = get_db(request)
        form = await read_form(request)
        points = to_int(form.get("points"))
        if points <= 0 or points > MAX_POINTS:
            return redirect("/", err="err_points")
        kind = "penalty" if form.get("action") == "penalty" else "award"
        delta = -points if kind == "penalty" else points
        comp_id = to_int(form.get("competition_id"))
        if comp_id and await db.first("SELECT id FROM competitions WHERE id = ?", comp_id) is None:
            comp_id = 0
        try:
            await apply_rank_change(db, to_int(form.get("participant_id")), delta, kind, form.get("reason", ""), comp_id)
        except LookupError:
            return redirect("/", err="err_participant")
        return redirect("/", msg="msg_saved")

    @app.post("/admin/competitions")
    async def add_competition(request: Request):
        if not is_admin(request):
            return RedirectResponse("/login", status_code=303)
        db = get_db(request)
        form = await read_form(request)
        name = form.get("name", "")[:120]
        if not name:
            return redirect("/competitions", err="err_name")

        def num(key: str, default: int) -> int:
            return max(0, min(to_int(form.get(key), default), MAX_POINTS))

        cid = await db.run(
            """
            INSERT INTO competitions (name, description, starts_at, min_rank, max_rank, prize_1, prize_2, prize_3, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'upcoming')
            """,
            name, form.get("description", "")[:1000], form.get("starts_at", "")[:20],
            num("min_rank", 0), num("max_rank", 0), num("prize_1", 100), num("prize_2", 60), num("prize_3", 30),
        )
        return redirect(f"/competitions/{cid}", msg="msg_saved")

    @app.post("/admin/competitions/{comp_id}/status")
    async def set_status(request: Request, comp_id: int):
        if not is_admin(request):
            return RedirectResponse("/login", status_code=303)
        form = await read_form(request)
        status = form.get("status", "")
        if status in STATUSES:
            await get_db(request).run("UPDATE competitions SET status = ? WHERE id = ?", status, comp_id)
        return redirect(f"/competitions/{comp_id}", msg="msg_saved")

    @app.post("/admin/competitions/{comp_id}/entries")
    async def add_entry(request: Request, comp_id: int):
        if not is_admin(request):
            return RedirectResponse("/login", status_code=303)
        db = get_db(request)
        form = await read_form(request)
        comp = await db.first("SELECT * FROM competitions WHERE id = ?", comp_id)
        person = await db.first("SELECT * FROM participants WHERE id = ?", to_int(form.get("participant_id")))
        if comp is None or person is None:
            return redirect(f"/competitions/{comp_id}", err="err_participant")
        if person["rank"] < comp["min_rank"] or (comp["max_rank"] and person["rank"] > comp["max_rank"]):
            return redirect(f"/competitions/{comp_id}", err="err_rank_range")
        await db.run(
            "INSERT OR IGNORE INTO competition_entries (competition_id, participant_id) VALUES (?, ?)",
            comp_id, person["id"],
        )
        return redirect(f"/competitions/{comp_id}", msg="msg_saved")

    @app.post("/admin/competitions/{comp_id}/place")
    async def set_place(request: Request, comp_id: int):
        if not is_admin(request):
            return RedirectResponse("/login", status_code=303)
        db = get_db(request)
        form = await read_form(request)
        pid = to_int(form.get("participant_id"))
        place = max(1, to_int(form.get("place"), 1))
        comp = await db.first("SELECT * FROM competitions WHERE id = ?", comp_id)
        entry = await db.first(
            "SELECT * FROM competition_entries WHERE competition_id = ? AND participant_id = ?", comp_id, pid
        )
        if comp is None or entry is None:
            return redirect(f"/competitions/{comp_id}", err="err_participant")

        def prize(p: int) -> int:
            return comp.get(f"prize_{p}", 0) if 1 <= p <= 3 else 0

        old_place = entry["place"]
        await db.run(
            "UPDATE competition_entries SET place = ? WHERE competition_id = ? AND participant_id = ?",
            place, comp_id, pid,
        )
        # Only the difference is applied, so changing a place never double-awards.
        diff = prize(place) - prize(old_place)
        if diff:
            await apply_rank_change(db, pid, diff, "prize", f"#{place}", comp_id)
        return redirect(f"/competitions/{comp_id}", msg="msg_saved")

    # -------- misc

    @app.get("/healthz")
    async def healthz():
        return Response("ok", media_type="text/plain")

    @app.exception_handler(404)
    async def not_found(request: Request, exc):  # noqa: ARG001
        return render(request, "404.html", status_code=404, section="")

    return app
