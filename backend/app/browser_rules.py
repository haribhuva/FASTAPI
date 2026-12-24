"""Headers that tell the browser to be careful (lesson 51)."""

from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

SAFE_HEADERS = {
    # Do not guess the kind of a file. Believe the Content-Type.
    "X-Content-Type-Options": "nosniff",
    # No other page may show ours inside a frame, to steal clicks.
    "Content-Security-Policy": "frame-ancestors 'none'",
    # Do not tell other websites which of our pages a visitor came from.
    "Referrer-Policy": "no-referrer",
}


class SafeHeaders:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        async def send_safely(message: Message) -> None:
            if message["type"] == "http.response.start":
                MutableHeaders(scope=message).update(SAFE_HEADERS)
            await send(message)

        await self.app(scope, receive, send_safely)
