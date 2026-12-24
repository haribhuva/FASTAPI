"""Proves the claims made in lesson 6."""

import socket
import subprocess
import sys
import threading
import time
from collections.abc import Iterator
from http.client import HTTPConnection
from http.server import HTTPServer
from pathlib import Path

import pytest

from lessons.lesson_06_internet.step1_works import FrontDesk
from lessons.lesson_06_internet.step3_better import ask


@pytest.fixture
def library_port() -> Iterator[int]:
    with HTTPServer(("127.0.0.1", 0), FrontDesk) as server:
        threading.Thread(target=server.serve_forever).start()
        yield server.server_port
        server.shutdown()


def test_a_response_has_a_status_headers_and_a_body(library_port: int) -> None:
    client = HTTPConnection("127.0.0.1", library_port, timeout=5)
    client.request("GET", "/books/dune")
    response = client.getresponse()
    body = response.read()
    client.close()
    assert (response.status, response.reason) == (200, "OK")
    assert response.getheader("Content-Type") == "text/plain"
    assert response.getheader("Content-Length") == str(len(body))
    assert body.decode() == "Dune is on shelf 4"


def test_a_healthy_server_is_still_heard(library_port: int) -> None:
    assert ask(library_port, "/books/dune", longest_wait=5) == "Dune is on shelf 4"


def test_a_silent_server_costs_only_the_time_we_allow() -> None:
    with socket.create_server(("127.0.0.1", 0)) as silent_server:
        port = silent_server.getsockname()[1]
        start = time.perf_counter()
        answer = ask(port, "/", longest_wait=0.3)
        waited = time.perf_counter() - start
    assert "not answering" in answer
    assert 0.25 < waited < 3


def test_a_closed_server_is_reported_differently() -> None:
    with socket.create_server(("127.0.0.1", 0)) as server:
        port = server.getsockname()[1]
    assert "closed" in ask(port, "/", longest_wait=1)


def test_python_sets_no_time_limit_by_itself() -> None:
    assert socket.getdefaulttimeout() is None


def test_the_broken_client_waits_the_full_five_seconds() -> None:
    result = subprocess.run(
        [sys.executable, str(Path(__file__).parent / "step2_breaks.py")],
        capture_output=True,
        text=True,
        check=True,
        timeout=30,
    )
    assert "Still nothing after 5" in result.stdout
