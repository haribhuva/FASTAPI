"""Step 3: let the tool write JSON, and tell the truth in the status code."""

import json
from http import HTTPStatus

BOOKS = {1: 'The "Little" Prince'}


def get_book(book_id: int) -> tuple[int, str]:
    """Return a status code and a body."""
    if book_id not in BOOKS:
        return HTTPStatus.NOT_FOUND, json.dumps({"detail": "Book not found"})
    return HTTPStatus.OK, json.dumps({"id": book_id, "title": BOOKS[book_id]})


if __name__ == "__main__":
    for book_id in [1, 99]:
        status, body = get_book(book_id)
        print("Sent:", body)
        answer = json.loads(body)
        if status == HTTPStatus.OK:
            print(int(status), "Come and collect:", answer["title"])
        else:
            print(int(status), "Sorry:", answer["detail"])
