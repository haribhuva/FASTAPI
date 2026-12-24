"""Rules for browsers: careful headers, and no forged requests (51 and 56)."""

from urllib.parse import urlsplit

from fastapi.responses import JSONResponse
from starlette.datastructures import Headers, MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.security_log import security_log

SAFE_HEADERS = {
    # Do not guess the kind of a file. Believe the Content-Type.
    "X-Content-Type-Options": "nosniff",
    # No other page may show ours inside a frame, to steal clicks.
    "Content-Security-Policy": "frame-ancestors 'none'",
    # Do not tell other websites which of our pages a visitor came from.
    "Referrer-Policy": "no-referrer",
}


# For one year, the browser uses only HTTPS for us, even if a link says http.
ONLY_HTTPS = {"Strict-Transport-Security": "max-age=31536000"}


def safe_headers(environment: str) -> dict[str, str]:
    return SAFE_HEADERS | (ONLY_HTTPS if environment == "production" else {})


class SafeHeaders:
    def __init__(self, app: ASGIApp, headers: dict[str, str]) -> None:
        self.app = app
        self.headers = headers

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        async def send_safely(message: Message) -> None:
            if message["type"] == "http.response.start":
                MutableHeaders(scope=message).update(self.headers)
            await send(message)

        await self.app(scope, receive, send_safely)


ONLY_READING = {"GET", "HEAD", "OPTIONS"}
FORGED = {"code": "foreign_page", "detail": "This page may not change anything here"}


class OnlyOurPages:
    """Refuse changes that a foreign website asks for in the name of our visitor."""

    def __init__(self, app: ASGIApp, allowed_origins: list[str]) -> None:
        self.app = app
        self.allowed_origins = set(allowed_origins)

    def is_ours(self, headers: Headers) -> bool:
        origin = headers.get("origin")
        if origin in self.allowed_origins:
            return True
        # Modern browsers judge this themselves, and look at http or https too.
        site = headers.get("sec-fetch-site")
        if site is not None:
            return site in {"same-origin", "none"}
        # Old browsers send only Origin. Programs such as curl send neither,
        # but they do not hold the cookies of our visitors.
        return origin is None or urlsplit(origin).netloc == headers.get("host")

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        changing = scope["type"] == "http" and scope["method"] not in ONLY_READING
        if changing and not self.is_ours(Headers(scope=scope)):
            security_log.note("foreign_page")
            await JSONResponse(FORGED, status_code=403)(scope, receive, send)
            return
        await self.app(scope, receive, send)
