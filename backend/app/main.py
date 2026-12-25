"""The Smart Library API. This file joins the parts."""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from app import ask, assistant, books, health, loans, login, members, reviews
from app.browser_rules import OnlyOurPages, SafeHeaders, safe_headers
from app.cache import common_memory
from app.errors import add_error_handlers
from app.limits import Buckets, RateLimit
from app.metrics import show_metrics
from app.request_facts import RequestFacts, set_up_logs
from app.settings import get_settings

MOST_BYTES = 1_000_000  # for the body of a request

logger = logging.getLogger("library")
settings = get_settings()
set_up_logs(settings.log_format)
buckets = Buckets(
    settings.burst_of_requests,
    settings.requests_per_second,
    shared=common_memory(),
    name="visits",
)

on_the_internet = settings.environment == "production"
logger.info("environment: %s", settings.environment)

app = FastAPI(
    title="Smart Library",
    lifespan=show_metrics,
    max_body_size=MOST_BYTES,
    # Without the list of all routes, /docs is gone too.
    openapi_url=None if on_the_internet else "/openapi.json",
)
add_error_handlers(app)
# The last one is the outermost one. Read this list from the bottom to the top.
app.add_middleware(GZipMiddleware, minimum_size=1_000, compresslevel=5)
app.add_middleware(OnlyOurPages, allowed_origins=settings.allowed_origins)
app.add_middleware(RateLimit, buckets=buckets)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type", "Idempotency-Key", "X-Request-ID"],
    expose_headers=["X-Request-ID", "Retry-After"],
)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=settings.allowed_hosts)
app.add_middleware(SafeHeaders, headers=safe_headers(settings.environment))
app.add_middleware(RequestFacts)
app.include_router(login.router)
app.include_router(books.router)
app.include_router(reviews.router)
app.include_router(members.router)
app.include_router(loans.router)
app.include_router(ask.router)
app.include_router(assistant.router)
app.include_router(health.router)


@app.get("/")
def welcome() -> dict[str, str]:
    """Say hello, so that visitors know the library is open."""
    return {"message": "Welcome to the Smart Library"}
