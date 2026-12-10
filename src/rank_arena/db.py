"""Database access.

`D1Database` wraps the Cloudflare D1 binding (production).
`SqliteDatabase` wraps a local sqlite3 file (local development and tests).
Both expose the same async API: `all`, `first`, `run`.
"""

from __future__ import annotations

import sqlite3
from typing import Any


def _to_py(value: Any) -> Any:
    """Convert a JS proxy (Pyodide) into plain Python objects."""
    if hasattr(value, "to_py"):
        return value.to_py()
    return value


class D1Database:
    def __init__(self, binding: Any) -> None:
        self._binding = binding

    def _stmt(self, sql: str, params: tuple) -> Any:
        stmt = self._binding.prepare(sql)
        if params:
            stmt = stmt.bind(*params)
        return stmt

    async def all(self, sql: str, *params: Any) -> list[dict]:
        result = _to_py(await self._stmt(sql, params).all())
        rows = result["results"] if isinstance(result, dict) else _to_py(result.results)
        return [dict(r) for r in (rows or [])]

    async def first(self, sql: str, *params: Any) -> dict | None:
        rows = await self.all(sql, *params)
        return rows[0] if rows else None

    async def run(self, sql: str, *params: Any) -> int:
        """Execute a write. Returns the last inserted row id (0 if none)."""
        result = _to_py(await self._stmt(sql, params).run())
        meta = result.get("meta", {}) if isinstance(result, dict) else _to_py(result.meta)
        return int((meta or {}).get("last_row_id") or 0)


class SqliteDatabase:
    def __init__(self, path: str = ":memory:") -> None:
        self._conn = sqlite3.connect(path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row

    def execute_script(self, sql: str) -> None:
        self._conn.executescript(sql)
        self._conn.commit()

    async def all(self, sql: str, *params: Any) -> list[dict]:
        return [dict(r) for r in self._conn.execute(sql, params).fetchall()]

    async def first(self, sql: str, *params: Any) -> dict | None:
        rows = await self.all(sql, *params)
        return rows[0] if rows else None

    async def run(self, sql: str, *params: Any) -> int:
        cur = self._conn.execute(sql, params)
        self._conn.commit()
        return int(cur.lastrowid or 0)
