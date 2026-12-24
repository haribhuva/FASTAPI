# Lesson 49: Solutions

## Easy

1. Middleware. It is for every answer.
2. A dependency. It must know the loan and the member.
3. Middleware. It must decide before anybody reads the body.
4. A dependency. It gives the member to the route.

## Medium

`my_switch.py`:

```python
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

ONLY_READING = {"GET", "HEAD", "OPTIONS"}


def make_app() -> FastAPI:
    app = FastAPI()
    app.state.read_only = False

    @app.middleware("http")
    async def guard(request: Request, call_next):  # noqa: ANN202
        if app.state.read_only and request.method not in ONLY_READING:
            return JSONResponse(
                {"detail": "Only reading is possible now"},
                status_code=503,
                headers={"Retry-After": "600"},
            )
        return await call_next(request)

    @app.get("/books")
    def list_books() -> list[str]:
        return ["Dune"]

    @app.post("/books", status_code=201)
    def add_book() -> str:
        return "added"

    return app
```

`test_my_switch.py`:

```python
from fastapi.testclient import TestClient

from lessons.lesson_49_middleware.my_switch import make_app


def test_the_switch() -> None:
    app = make_app()
    client = TestClient(app)
    assert client.post("/books").status_code == 201
    app.state.read_only = True
    refused = client.post("/books")
    assert (refused.status_code, refused.headers["retry-after"]) == (503, "600")
    assert client.get("/books").status_code == 200
```

The list names what is **allowed**. A list of forbidden methods would forget one, for example `PATCH`.

## Hard

`my_order.py`:

```python
from typing import Annotated

from fastapi import BackgroundTasks, Depends, FastAPI
from fastapi.testclient import TestClient

app = FastAPI()
order: list[str] = []


@app.middleware("http")
async def inner(request, call_next):  # noqa: ANN001, ANN201
    order.append("inner in")
    response = await call_next(request)
    order.append("inner out")
    return response


@app.middleware("http")
async def outer(request, call_next):  # noqa: ANN001, ANN201
    order.append("outer in")
    response = await call_next(request)
    order.append("outer out")
    return response


def helper():  # noqa: ANN201
    order.append("dependency before")
    yield "help"
    order.append("dependency after")


@app.get("/")
def route(jobs: BackgroundTasks, help_: Annotated[str, Depends(helper)]) -> None:
    order.append("route")
    jobs.add_task(order.append, "job")


if __name__ == "__main__":
    TestClient(app).get("/")
    print("\n".join(order))
```

```text
outer in
inner in
dependency before
route
inner out
outer out
job
dependency after
```

The surprise: the middlewares are finished **before** the job and the end of the dependency. `call_next` comes back as soon as the answer **begins**. The background task and the clean-up happen after the answer has been sent.

So the time that such a middleware measures does not contain the background task. And in lesson 31, the session closes at the very end.

## Quiz

1. No route was found, so no dependency runs.
2. The one added last.
3. The part that turns it into an answer lies further inside.
4. A second address for the same function walks past it.
5. The rest of the app never sees the request. The middleware must answer by itself.
