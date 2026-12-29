"""A number, a time and a log line for each request (lesson 50)."""

import json
import logging
import re
import time
import uuid
from contextvars import ContextVar
from datetime import UTC, datetime

from starlette.datastructures import Headers, MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.metrics import note_visit

logger = logging.getLogger("library.visits")

# A visitor may send a number, but nothing that could forge a line in our log.
GOOD_NUMBER = re.compile(r"[A-Za-z0-9-]{8,64}")

# Each request sees its own value here, even if many are answered at the same time.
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
            seconds = time.perf_counter() - start
            note_visit(scope, status, seconds)
            self.write(scope["method"], scope["path"], status, seconds * 1000)

    def write(self, method: str, path: str, status: int, needed: float) -> None:
        # A machine asks every few seconds. Only its bad news is worth a line.
        if path.startswith("/health/") and status == 200:
            return
        # %r shows line breaks as \n, so one visit is always one line.
        facts = {
            "method": method,
            "path": path,
            "status": status,
            "ms": round(needed, 1),
        }
        logger.info("%s %r %s %.1f ms", *facts.values(), extra={"facts": facts})


class AddNumber(logging.Filter):
    """Give every log line the number of the request that it belongs to."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = request_id.get()
        return True


# PostgreSQL explains an error with the values of the row, such as an email address.
DETAIL = re.compile(r"DETAIL:.*?(?=\n\[SQL|\n\(Background|\n\nThe above|\Z)", re.DOTALL)


class HideDetail(logging.Filter):
    """Take the values out of the long error texts that Uvicorn writes (lesson 67)."""

    def filter(self, record: logging.LogRecord) -> bool:
        if record.exc_info and not record.exc_text:
            text = logging.Formatter().formatException(record.exc_info)
            record.exc_text = DETAIL.sub("DETAIL: (hidden)", text)
        return True


class JsonLines(logging.Formatter):
    """One line, one JSON object. A program can search in its fields (lesson 76)."""

    def format(self, record: logging.LogRecord) -> str:
        line = {
            "time": datetime.fromtimestamp(record.created, UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "request_id": getattr(record, "request_id", "-"),
            "message": record.getMessage(),
            **getattr(record, "facts", {}),
        }
        if record.exc_text:
            line["error"] = record.exc_text
        elif record.exc_info:
            line["error"] = self.formatException(record.exc_info)
        return json.dumps(line, default=str)


def set_up_logs(log_format: str = "text") -> None:
    """Show all lines of the library in the terminal, with their request number."""
    crashes = logging.getLogger("uvicorn.error")
    if not any(isinstance(rule, HideDetail) for rule in crashes.filters):
        crashes.addFilter(HideDetail())
    library = logging.getLogger("library")
    library.setLevel(logging.INFO)
    if not library.handlers:
        handler = logging.StreamHandler()
        handler.addFilter(AddNumber())
        text = "%(levelname)s %(name)s [%(request_id)s] %(message)s"
        as_json = log_format == "json"
        handler.setFormatter(JsonLines() if as_json else logging.Formatter(text))
        library.addHandler(handler)
        if as_json:
            # Crashes too, or their long texts would tear the lines apart.
            crashes.addHandler(handler)
            crashes.propagate = False
