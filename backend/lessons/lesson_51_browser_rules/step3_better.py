"""Step 3: exact rules for origins and hosts, safe headers, and small answers."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.testclient import TestClient
from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from lessons.lesson_51_browser_rules.library import FRONTEND, make_app

SAFE_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "Content-Security-Policy": "frame-ancestors 'none'",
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


def safe_app() -> FastAPI:
    app = make_app()
    app.add_middleware(GZipMiddleware, minimum_size=1_000, compresslevel=5)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost"])
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[FRONTEND],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["Content-Type"],
    )
    app.add_middleware(SafeHeaders)
    return app


if __name__ == "__main__":
    client = TestClient(safe_app(), base_url="http://localhost")
    forged = client.post("/forgotten-password", headers={"Host": "free-prizes.example"})
    print("a forged host:", forged.status_code, forged.text)
    answer = client.get("/books")
    for name in (*SAFE_HEADERS, "Content-Encoding", "Content-Length"):
        print(f"{name}: {answer.headers[name]}")
    print("unpacked:", len(answer.content), "bytes")
