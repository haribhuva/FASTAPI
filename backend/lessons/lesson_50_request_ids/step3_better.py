"""Step 3: the same with pure ASGI. It checks the number, and it sees errors too."""

import logging
import re
import time
import uuid
from contextvars import ContextVar

from fastapi import FastAPI
from fastapi.testclient import TestClient
from starlette.datastructures import Headers, MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from lessons.lesson_50_request_ids.library import make_app

logger = logging.getLogger("library.visits")
GOOD_NUMBER = re.compile(r"[A-Za-z0-9-]{8,64}")
request_id: ContextVar[str] = ContextVar("request_id", default="-")


class RequestFacts:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        sent = Headers(scope=scope).get("x-request-id", "")
        number = sent if GOOD_NUMBER.fullmatch(sent) else uuid.uuid4().hex
        request_id.set(number)
        status = 500  # if the app crashes, nobody tells us another number
        start = time.perf_counter()

        async def send_with_number(message: Message) -> None:
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
                MutableHeaders(scope=message)["X-Request-ID"] = number
            await send(message)

        try:
            await self.app(scope, receive, send_with_number)
        finally:
            milliseconds = (time.perf_counter() - start) * 1000
            logger.info(
                "%s %s %r %s %.1f ms",
                number,
                scope["method"],
                scope["path"],
                status,
                milliseconds,
            )


class AddNumber(logging.Filter):
    """Give every log line the number of the request that it belongs to."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = request_id.get()
        return True


def safe_app() -> FastAPI:
    app = make_app()
    app.add_middleware(RequestFacts)
    return app


if __name__ == "__main__":
    logging.basicConfig(format="%(message)s")
    logger.setLevel(logging.INFO)
    client = TestClient(safe_app(), raise_server_exceptions=False)
    client.get("/books", headers={"X-Request-ID": "shop-4711"})
    client.get("/books", headers={"X-Request-ID": "<script>"})
    client.get("/broken")
