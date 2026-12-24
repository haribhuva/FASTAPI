"""Step 2: DO NOT USE IN PRODUCTION. A hand-made app that trusts everything."""

import json


async def app(scope, receive, send) -> None:  # noqa: ANN001
    """Take a new book, and say how many pages it has."""
    if scope["type"] != "http":
        return

    # The mistake: a large body arrives in several pieces. This takes only the first.
    message = await receive()
    # The mistake: nothing checks the JSON or the fields.
    book = json.loads(message["body"])
    answer = {"title": book["title"], "pages": book["pages"]}

    await send(
        {
            "type": "http.response.start",
            "status": 201,
            "headers": [(b"content-type", b"application/json")],
        }
    )
    await send({"type": "http.response.body", "body": json.dumps(answer).encode()})
