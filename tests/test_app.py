from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from rank_arena import auth
from rank_arena.db import SqliteDatabase
from rank_arena.i18n import LANGUAGES, all_keys
from rank_arena.main import create_app

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture()
def db():
    database = SqliteDatabase(":memory:")
    for m in sorted((ROOT / "migrations").glob("*.sql")):
        database.execute_script(m.read_text())
    return database


@pytest.fixture()
def client(db, monkeypatch):
    monkeypatch.setenv("ADMIN_PASSWORD", "secret-pass")
    monkeypatch.setenv("SECRET_KEY", "test-key")
    return TestClient(create_app(local_db=db))


@pytest.fixture()
def admin(client):
    r = client.post("/login", data={"password": "secret-pass"}, follow_redirects=False)
    assert r.status_code == 303
    return client


def rank_of(db, name):
    return db._conn.execute("SELECT rank FROM participants WHERE name = ?", (name,)).fetchone()[0]


def test_every_key_has_all_languages():
    for key, entry in all_keys().items():
        for lang in LANGUAGES:
            assert entry.get(lang), f"{key} missing {lang}"


def test_public_pages_render(client):
    for path in ["/", "/?view=month", "/competitions", "/history", "/login"]:
        assert client.get(path).status_code == 200, path
    assert client.get("/competitions/999").status_code == 404


def test_wrong_password(client):
    r = client.post("/login", data={"password": "nope"})
    assert r.status_code == 401
    assert "Parol noto" in r.text  # Uzbek is the default language


def test_admin_actions_require_login(client, db):
    r = client.post("/admin/participants", data={"name": "X", "rank": "1000"}, follow_redirects=False)
    assert r.headers["location"] == "/login"
    assert db._conn.execute("SELECT COUNT(*) FROM participants").fetchone()[0] == 0


def test_add_rank_and_penalty(admin, db):
    admin.post("/admin/participants", data={"name": "Aziz", "rank": "1000"})
    pid = db._conn.execute("SELECT id FROM participants").fetchone()[0]
    admin.post("/admin/rank", data={"participant_id": pid, "points": "120", "action": "award", "reason": "win"})
    assert rank_of(db, "Aziz") == 1120
    admin.post("/admin/rank", data={"participant_id": pid, "points": "40", "action": "penalty", "reason": "late"})
    assert rank_of(db, "Aziz") == 1080
    # rank never goes below zero
    admin.post("/admin/rank", data={"participant_id": pid, "points": "5000", "action": "penalty"})
    assert rank_of(db, "Aziz") == 0
    page = admin.get("/").text
    assert "Aziz" in page and "late" in page
    hist = admin.get(f"/history?participant={pid}").text
    assert "win" in hist and "+120" in hist


def test_invalid_points_rejected(admin, db):
    admin.post("/admin/participants", data={"name": "A", "rank": "1000"})
    r = admin.post("/admin/rank", data={"participant_id": 1, "points": "-5", "action": "award"}, follow_redirects=False)
    assert "err=err_points" in r.headers["location"]
    assert rank_of(db, "A") == 1000


def test_competition_flow(admin, db):
    admin.post("/admin/participants", data={"name": "Strong", "rank": "1600"})
    admin.post("/admin/participants", data={"name": "Newbie", "rank": "900"})
    r = admin.post(
        "/admin/competitions",
        data={"name": "Algo Cup", "min_rank": "1500", "max_rank": "0", "prize_1": "100", "prize_2": "60", "prize_3": "30"},
        follow_redirects=False,
    )
    cid = int(r.headers["location"].split("/")[2].split("?")[0])

    page = admin.get(f"/competitions/{cid}").text
    assert "Strong (1600)" in page and "Newbie (900)" not in page  # only eligible ranks offered

    newbie = db._conn.execute("SELECT id FROM participants WHERE name='Newbie'").fetchone()[0]
    r = admin.post(f"/admin/competitions/{cid}/entries", data={"participant_id": newbie}, follow_redirects=False)
    assert "err_rank_range" in r.headers["location"]

    strong = db._conn.execute("SELECT id FROM participants WHERE name='Strong'").fetchone()[0]
    admin.post(f"/admin/competitions/{cid}/entries", data={"participant_id": strong})
    admin.post(f"/admin/competitions/{cid}/place", data={"participant_id": strong, "place": "2"})
    assert rank_of(db, "Strong") == 1660
    # changing 2nd -> 1st only adds the difference
    admin.post(f"/admin/competitions/{cid}/place", data={"participant_id": strong, "place": "1"})
    assert rank_of(db, "Strong") == 1700

    admin.post(f"/admin/competitions/{cid}/status", data={"status": "live"})
    assert db._conn.execute("SELECT status FROM competitions WHERE id=?", (cid,)).fetchone()[0] == "live"
    comp_board = admin.get(f"/?view=comp&comp={cid}").text
    assert "+100" in comp_board


def test_language_switch(client):
    r = client.get("/lang?code=ru&next=/competitions", follow_redirects=False)
    assert r.headers["location"] == "/competitions"
    client.cookies.set("lang", "ru")
    assert "Соревнования" in client.get("/competitions").text
    client.cookies.set("lang", "en")
    assert "All competitions" in client.get("/competitions").text


def test_open_redirect_blocked(client):
    r = client.get("/lang?code=en&next=//evil.com", follow_redirects=False)
    assert r.headers["location"] == "/"


def test_escaping(admin):
    admin.post("/admin/participants", data={"name": "<script>x</script>", "rank": "1"})
    assert "<script>x</script>" not in admin.get("/").text


def test_token():
    tok = auth.make_token("k", now=1000)
    assert auth.verify_token("k", tok, now=1001)
    assert not auth.verify_token("other", tok, now=1001)
    assert not auth.verify_token("k", tok, now=1000 + auth.SESSION_SECONDS + 1)
    assert not auth.verify_token("k", tok.replace("admin", "admim"), now=1001)


def test_one_time_password_then_own_password(db, monkeypatch):
    import asyncio
    monkeypatch.delenv("ADMIN_PASSWORD", raising=False)
    monkeypatch.setenv("SECRET_KEY", "test-key")
    asyncio.run(db.run("INSERT INTO settings (key, value) VALUES ('one_time_password_hash', ?)",
                       auth.hash_password("otp-123456")))
    c = TestClient(create_app(local_db=db))

    r = c.post("/login", data={"password": "otp-123456"}, follow_redirects=False)
    assert r.headers["location"] == "/admin/password?first=1"
    # the one-time password is burned
    assert db._conn.execute("SELECT COUNT(*) FROM settings WHERE key='one_time_password_hash'").fetchone()[0] == 0
    assert TestClient(create_app(local_db=db)).post("/login", data={"password": "otp-123456"}, follow_redirects=False).status_code != 303

    assert c.post("/admin/password", data={"new_password": "short", "confirm_password": "short"}).status_code == 400
    assert c.post("/admin/password", data={"new_password": "longenough1", "confirm_password": "different1"}).status_code == 400
    r = c.post("/admin/password", data={"new_password": "longenough1", "confirm_password": "longenough1"}, follow_redirects=False)
    assert "msg=pw_changed" in r.headers["location"]

    fresh = TestClient(create_app(local_db=db))
    assert fresh.post("/login", data={"password": "wrong-pass"}).status_code == 401
    r = fresh.post("/login", data={"password": "longenough1"}, follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == "/"


def test_password_page_requires_login(client):
    r = client.get("/admin/password", follow_redirects=False)
    assert r.headers["location"] == "/login"
    r = client.post("/admin/password", data={"new_password": "x" * 10, "confirm_password": "x" * 10}, follow_redirects=False)
    assert r.headers["location"] == "/login"


def test_password_hash_roundtrip():
    h = auth.hash_password("hello-world")
    assert auth.verify_password(h, "hello-world")
    assert not auth.verify_password(h, "hello-worle")
    assert not auth.verify_password("garbage", "x")
