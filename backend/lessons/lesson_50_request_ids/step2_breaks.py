"""Step 2: DO NOT USE IN PRODUCTION. Trust the visitor, and forget the errors."""

import logging

from fastapi import Request
from fastapi.testclient import TestClient

from lessons.lesson_50_request_ids.library import make_app

logger = logging.getLogger("library.visits")
app = make_app()


@app.middleware("http")
async def request_facts(request: Request, call_next):  # noqa: ANN001, ANN201
    # The mistake: the visitor chooses the text that we write into our log.
    number = request.query_params.get("request_id", "none")
    response = await call_next(request)
    logger.info("%s %s %s", number, request.url.path, response.status_code)
    return response


if __name__ == "__main__":
    logging.basicConfig(format="%(message)s")
    logger.setLevel(logging.INFO)
    client = TestClient(app, raise_server_exceptions=False)
    forged = "7\nlibrary.visits: the director logged in"
    client.get("/books", params={"request_id": forged})
    client.get("/broken")
    print("(no line about /broken)")
