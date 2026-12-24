"""Step 1: a web app without any framework. Only the ASGI rules."""

import json

BOOKS = {"1": {"id": 1, "title": "Dune"}}


async def app(scope, receive, send) -> None:  # noqa: ANN001
    """Answer one request. Uvicorn calls this function."""
    if scope["type"] != "http":
        return

    print("Uvicorn gave us:", scope["method"], scope["path"])
    book = BOOKS.get(scope["path"].removeprefix("/books/"))
    if book is None:
        status, answer = 404, {"detail": "Book not found"}
    else:
        status, answer = 200, book

    await send(
        {
            "type": "http.response.start",
            "status": status,
            "headers": [(b"content-type", b"application/json")],
        }
    )
    await send({"type": "http.response.body", "body": json.dumps(answer).encode()})
