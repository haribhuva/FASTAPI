"""Numbers about all visits, for a program that watches the app (lesson 77)."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from prometheus_client import Counter, Histogram, start_http_server
from starlette.types import Scope

from app.settings import get_settings

METHODS = {"GET", "POST", "PUT", "DELETE", "HEAD", "OPTIONS", "PATCH"}

visits = Histogram(
    "library_visit_seconds",
    "How long the visits took",
    ["method", "route", "status"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10),
)
cache_answers = Counter(
    "library_cache_answers_total", "Was the answer in the cache?", ["result"]
)

ai_seconds = Histogram(
    "library_ai_seconds",
    "How long the model needed for a whole answer",
    buckets=(0.1, 0.5, 1, 2, 5, 10, 20, 40, 80),
)
ai_tokens = Counter("library_ai_tokens_total", "Tokens in and out", ["direction"])
# If "nothing_found" or "no_source" grows, the answers get worse (lesson 99).
ai_answers = Counter("library_ai_answers_total", "How questions ended", ["result"])


def note_visit(scope: Scope, status: int, seconds: float) -> None:
    """Count one visit. Every label has only a few possible values.

    So the route is "/books/{book_id}", and never "/books/7". Whatever a visitor
    invents is counted as "other", or strangers could fill our memory.
    """
    route = getattr(scope.get("route"), "path", "other")
    method = scope["method"] if scope["method"] in METHODS else "other"
    visits.labels(method, route, str(status)).observe(seconds)


@asynccontextmanager
async def show_metrics(app: FastAPI) -> AsyncIterator[None]:
    """Show the numbers at a door of their own, which visitors cannot reach."""
    settings = get_settings()
    if not settings.metrics_port:
        yield
        return
    server, thread = start_http_server(
        settings.metrics_port, addr=settings.metrics_address
    )
    yield
    server.shutdown()
    server.server_close()
    thread.join()
