"""Step 1: one function around every request."""

from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response
from fastapi.testclient import TestClient

app = FastAPI()
visits: list[str] = []


@app.middleware("http")
async def write_down(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    visits.append(f"in:  {request.method} {request.url.path}")
    response = await call_next(request)  # here the rest of the app does its work
    visits.append(f"out: {response.status_code}")
    response.headers["X-Library"] = "Smart Library"
    return response


@app.get("/books")
def list_books() -> list[str]:
    visits.append("     list_books")
    return ["Dune"]


if __name__ == "__main__":
    client = TestClient(app)
    for path in ("/books", "/nothing-here"):
        response = client.get(path)
        print(path, response.status_code, response.headers["x-library"])
    print("\n".join(visits))
