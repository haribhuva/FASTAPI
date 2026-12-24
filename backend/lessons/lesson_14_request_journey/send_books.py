"""Send four books to the app that is running on this computer."""

import json
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ADDRESS = "http://127.0.0.1:8000/books"

BOOKS = {
    "a good book": {"title": "Dune", "pages": 412},
    "an empty title": {"title": "", "pages": 412},
    "no pages": {"title": "Dune"},
    "a very long title": {"title": "D" * 200_000, "pages": 412},
}


def send(book: dict) -> int:
    """Send one book, and return the status of the answer."""
    body = json.dumps(book).encode()
    request = Request(ADDRESS, data=body, headers={"Content-Type": "application/json"})
    try:
        with urlopen(request, timeout=5) as response:
            return response.status
    except HTTPError as error:
        # urlopen raises an error for 4xx and 5xx answers.
        return error.code


if __name__ == "__main__":
    for name, book in BOOKS.items():
        print(f"{name}: {send(book)}")
