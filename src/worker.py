"""Cloudflare Python Worker entry point."""

from workers import asgi

from rank_arena.main import create_app

app = create_app()
Default = asgi.entrypoint(app)
