"""Step 1: the app fetches the picture of a book from another website."""

import httpx2


def fetch(address: str, transport: httpx2.BaseTransport | None = None) -> bytes:
    with httpx2.Client(transport=transport) as client:
        return client.get(address).content


def picture_shop(request: httpx2.Request) -> httpx2.Response:
    """A pretended website, so that this lesson needs no internet."""
    return httpx2.Response(200, content=b"(a picture)")


if __name__ == "__main__":
    shop = httpx2.MockTransport(picture_shop)
    print(fetch("https://covers.example/dune.png", shop))
