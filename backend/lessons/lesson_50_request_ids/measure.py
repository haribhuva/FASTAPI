"""What do ten middleware layers cost, in each style?

Run: uv run python -m lessons.lesson_50_request_ids.measure
"""

from starlette.types import ASGIApp, Receive, Scope, Send

from lessons.lesson_50_request_ids.library import make_app, microseconds


class Nothing:
    """A pure ASGI layer that only passes everything on."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        await self.app(scope, receive, send)


async def nothing(request, call_next):  # noqa: ANN001, ANN201
    return await call_next(request)


def with_layers(style: str, layers: int):  # noqa: ANN201
    app = make_app()
    for _ in range(layers):
        if style == "simple":
            app.middleware("http")(nothing)
        else:
            app.add_middleware(Nothing)
    return app


if __name__ == "__main__":
    print(f"without:            {microseconds(make_app()):5.0f} µs")
    for layers in (1, 10):
        for style in ("simple", "pure"):
            needed = microseconds(with_layers(style, layers))
            print(f"{layers:2} layers, {style:6}: {needed:5.0f} µs")
