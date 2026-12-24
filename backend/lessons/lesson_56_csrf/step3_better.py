"""Step 3: only our own pages may change something, and a GET never does."""

from urllib.parse import urlsplit

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from starlette.datastructures import Headers
from starlette.types import ASGIApp, Receive, Scope, Send

from lessons.lesson_56_csrf.library import EVIL, OURS, Browser, make_app

ONLY_READING = {"GET", "HEAD", "OPTIONS"}


class OnlyOurPages:
    def __init__(self, app: ASGIApp, allowed_origins: set[str] = frozenset()) -> None:
        self.app = app
        self.allowed_origins = allowed_origins

    def is_ours(self, headers: Headers) -> bool:
        origin = headers.get("origin")
        if origin is not None:
            our_own = urlsplit(origin).netloc == headers.get("host")
            return our_own or origin in self.allowed_origins
        return headers.get("sec-fetch-site", "none") in {"same-origin", "none"}

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        changing = scope["type"] == "http" and scope["method"] not in ONLY_READING
        if changing and not self.is_ours(Headers(scope=scope)):
            answer = JSONResponse({"detail": "Not from this page"}, status_code=403)
            await answer(scope, receive, send)
            return
        await self.app(scope, receive, send)


def safe_app() -> FastAPI:
    app = make_app(same_site="lax", change_by_link=False)
    app.add_middleware(OnlyOurPages)
    return app


if __name__ == "__main__":
    app = safe_app()
    asha = Browser(app, same_site="lax")
    print("our page:    ", asha.go(OURS, "POST", "/gifts", {"to": "ben"}))
    print("foreign form:", asha.go(EVIL, "POST", "/gifts", {"to": "eve"}))
    print("foreign link:", asha.go(EVIL, "GET", "/gifts/new?to=eve"))
    print(app.state.gifts)
