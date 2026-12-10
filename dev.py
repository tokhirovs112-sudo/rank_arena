"""Run RankArena locally without Cloudflare: python dev.py

Uses a local sqlite file (rank_arena_local.db) and serves /static from ./public.
Set ADMIN_PASSWORD and SECRET_KEY in the environment to log in as admin.
"""

import os
from pathlib import Path

import uvicorn
from fastapi.staticfiles import StaticFiles

from src.rank_arena.db import SqliteDatabase
from src.rank_arena.main import create_app

ROOT = Path(__file__).parent
os.environ.setdefault("ADMIN_PASSWORD", "admin")
os.environ.setdefault("SECRET_KEY", "local-dev-secret")

db = SqliteDatabase(str(ROOT / "rank_arena_local.db"))
for migration in sorted((ROOT / "migrations").glob("*.sql")):
    db.execute_script(migration.read_text())

app = create_app(local_db=db)
app.mount("/static", StaticFiles(directory=ROOT / "public" / "static"), name="static")

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
