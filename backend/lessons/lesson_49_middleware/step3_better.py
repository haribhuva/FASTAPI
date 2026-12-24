"""Step 3: middleware for all requests, dependencies for the rules of a route."""

from collections.abc import Awaitable, Callable
from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, Header, HTTPException, Request
from fastapi import Response as Answer
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient

Next = Callable[[Request], Awaitable[Answer]]


async def add_name(request: Request, call_next: Next) -> Answer:
    response = await call_next(request)
    response.headers["X-Library"] = "Smart Library"
    return response


async def close_at_night(request: Request, call_next: Next) -> Answer:
    """A middleware must return its answer. It must not raise an HTTPException."""
    if request.app.state.closed:
        return JSONResponse({"detail": "The library is closed"}, status_code=503)
    return await call_next(request)


def only_office(x_office_key: Annotated[str | None, Header()] = None) -> None:
    """The rule belongs to the routes, wherever their address is."""
    if x_office_key is None:
        raise HTTPException(401, "Only for the office")


office = APIRouter(dependencies=[Depends(only_office)])


@office.get("/office/report")
@office.get("/reports/office")
def report() -> str:
    return "secret numbers"


app = FastAPI()
app.state.closed = False
app.middleware("http")(close_at_night)  # added first: inside
app.middleware("http")(add_name)  # added last: outside, so it sees every answer
app.include_router(office)


if __name__ == "__main__":
    client = TestClient(app)
    for path in ("/office/report", "/reports/office"):
        print(path, client.get(path).status_code)
    app.state.closed = True
    response = client.get("/office/report")
    print("at night:", response.status_code, response.headers["x-library"])
