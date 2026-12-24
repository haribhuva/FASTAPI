"""Rules for browsers: careful headers, and no forged requests (51 and 56)."""

from urllib.parse import urlsplit

from fastapi.responses import JSONResponse
from starlette.datastructures import Headers, MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

SAFE_HEADERS = {
    # Do not guess the kind of a file. Believe the Content-Type.
    "X-Content-Type-Options": "nosniff",
    # No other page may show ours inside a frame, to steal clicks.
    "Content-Security-Policy": "frame-ancestors 'none'",
    # Do not tell other websites which of our pages a visitor came from.
    "Referrer-Policy": "no-referrer",
}


class SafeHeaders:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        async def send_safely(message: Message) -> None:
            if message["type"] == "http.response.start":
                MutableHeaders(scope=message).update(SAFE_HEADERS)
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
        if origin is not None:
            our_own = urlsplit(origin).netloc == headers.get("host")
            return our_own or origin in self.allowed_origins
        # Every modern browser sends this. Programs such as curl send neither,
        # but they do not hold the cookies of our visitors.
        return headers.get("sec-fetch-site", "none") in {"same-origin", "none"}

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        changing = scope["type"] == "http" and scope["method"] not in ONLY_READING
        if changing and not self.is_ours(Headers(scope=scope)):
            await JSONResponse(FORGED, status_code=403)(scope, receive, send)
            return
        await self.app(scope, receive, send)
