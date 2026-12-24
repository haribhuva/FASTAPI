"""A small server that only this computer should see, and a pretended login."""

import threading
from collections.abc import Iterator
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Annotated

from fastapi import Header, HTTPException

LIBRARIANS = {"libby"}


class Inside(BaseHTTPRequestHandler):
    """It trusts everybody who can reach it, as many inner servers do."""

    def do_GET(self) -> None:
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"inner report: the key of the safe is 4711")

    def log_message(self, *args: object) -> None:
        pass


@contextmanager
def inner_server() -> Iterator[str]:
    """Run it on a free port of this computer, and return its address."""
    server = HTTPServer(("127.0.0.1", 0), Inside)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        yield f"http://127.0.0.1:{server.server_port}/report"
    finally:
        server.shutdown()
        server.server_close()


def get_name(x_name: Annotated[str | None, Header()] = None) -> str:
    """Only for this lesson. A real app looks at the session (lesson 54)."""
    if x_name is None:
        raise HTTPException(401, "Please log in")
    return x_name


def get_librarian(x_name: Annotated[str | None, Header()] = None) -> str:
    if get_name(x_name) not in LIBRARIANS:
        raise HTTPException(403, "Only for librarians")
    return x_name
