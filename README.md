# RankArena

A LeetCode-style rank website: leaderboard, rank-based competitions, adding rank to participants and subtracting rank as a penalty. Every change is kept in a rank log.

- **Language:** Python (FastAPI + Jinja2)
- **Hosting:** Cloudflare Python Workers
- **Database:** Cloudflare D1 (`rank-arena-db`)
- **UI:** Uzbek / Russian / English, dark and light mode, works on phones

## Features

| # | Feature | Where |
|---|---------|-------|
| 1 | Leaderboard (all time, last 30 days, per competition) | `/` |
| 2 | Rank-based competitions (min/max rank; only eligible participants can be entered) | `/competitions/<id>` |
| 3 | Create a competition (prizes for places 1–3) | `/competitions` (admin) |
| 4 | Add rank to a participant (optionally tied to a competition) | `/` side panel (admin) |
| 5 | Penalty: subtract rank (rank never goes below 0) | `/` side panel (admin) |
| + | Rank log: every award, prize and penalty with its reason | `/history` |

Only the admin can change data.

**Admin login:** log in at `/login` with the one-time password. It works once; the site then asks you to set your own
admin password (stored as a PBKDF2 hash in D1). Change it any time via **Change password** in the top bar.
Lost it? Put a new one-time password hash into the `settings` table (key `one_time_password_hash`), or set the
optional `ADMIN_PASSWORD` secret as a fallback.

## Deploy (GitHub Actions → Cloudflare)

Every push to `main` runs the tests, applies database migrations and deploys.
Add these **repository secrets** (GitHub → Settings → Secrets and variables → Actions):

| Secret | Value |
|--------|-------|
| `CLOUDFLARE_API_TOKEN` | Cloudflare → My Profile → API Tokens → *Create token* → template **Edit Cloudflare Workers**, then add the permission **Account → D1 → Edit** |
| `CLOUDFLARE_ACCOUNT_ID` | Cloudflare dashboard → Workers & Pages → *Account ID* (right side) |
| `ADMIN_PASSWORD` | *Optional* fallback admin password |
| `SECRET_KEY` | Any long random string (signs the login cookie) |

Then run the workflow (Actions → *Test and deploy to Cloudflare* → *Run workflow*). The site will be at
`https://rank-arena.<your-subdomain>.workers.dev`.

## Run locally

```bash
uv run --no-default-groups --group test python dev.py   # http://127.0.0.1:8000, admin password: admin
uv run --no-default-groups --group test pytest          # tests
```

Locally the app uses a sqlite file instead of D1. To run inside the real Workers runtime: `uv run pywrangler dev`.

## Project layout

```
src/worker.py              Cloudflare entry point
src/rank_arena/main.py     routes and business logic
src/rank_arena/db.py       D1 + local sqlite adapters
src/rank_arena/i18n.py     uz / ru / en texts
src/rank_arena/templates.py HTML templates
src/rank_arena/auth.py     admin login cookie
public/static/             CSS (themes) and JS (theme toggle)
migrations/                D1 schema
tests/                     pytest suite
```
