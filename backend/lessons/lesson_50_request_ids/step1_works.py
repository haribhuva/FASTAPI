"""Step 1: a number and a time for each request, with the simple style."""

import logging
import time
import uuid

from fastapi import Request
from fastapi.testclient import TestClient

from lessons.lesson_50_request_ids.library import make_app

logger = logging.getLogger("library.visits")
app = make_app()


@app.middleware("http")
async def request_facts(request: Request, call_next):  # noqa: ANN001, ANN201
    number = uuid.uuid4().hex
    start = time.perf_counter()
    response = await call_next(request)
    milliseconds = (time.perf_counter() - start) * 1000
    logger.info(
        "%s %s %s %s %.1f ms",
        number,
        request.method,
        request.url.path,
        response.status_code,
        milliseconds,
    )
    response.headers["X-Request-ID"] = number
    return response


if __name__ == "__main__":
    logging.basicConfig(format="%(name)s %(message)s")
    logger.setLevel(logging.INFO)
    response = TestClient(app).get("/books")
    print("the visitor sees", response.headers["x-request-id"])
