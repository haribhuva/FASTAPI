"""Step 2: DO NOT USE IN PRODUCTION. A guard in the wrong place."""

from collections.abc import Awaitable, Callable

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.testclient import TestClient

app = FastAPI()
Next = Callable[[Request], Awaitable[Response]]


@app.middleware("http")
async def guard(request: Request, call_next: Next) -> Response:
    """Only the office may open addresses that begin with /office."""
    if request.url.path.startswith("/office") and "x-office-key" not in request.headers:
        raise HTTPException(401, "Only for the office")
    return await call_next(request)


@app.get("/office/report")
def report() -> str:
    return "secret numbers"


@app.get("/reports/office")
def the_same_report_at_a_new_address() -> str:
    return "secret numbers"


if __name__ == "__main__":
    client = TestClient(app, raise_server_exceptions=False)
    for path in ("/office/report", "/reports/office"):
        response = client.get(path)
        print(path, response.status_code, response.text)
