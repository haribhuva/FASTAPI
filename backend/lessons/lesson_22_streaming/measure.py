"""Measure three ways to send a long list from a real server.

You only need to run this file. You do not need to understand each line.
"""

import http.client
import subprocess
import sys
import time
from collections.abc import Iterator
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import PlainTextResponse, StreamingResponse

BACKEND = Path(__file__).parents[2]
PORT = 8768

app = FastAPI()


def make_pieces(lines: int, together: int) -> Iterator[str]:
    piece = []
    for number in range(1, lines + 1):
        piece.append(f"{number},Book {number}\n")
        if len(piece) == together:
            yield "".join(piece)
            piece = []
    yield "".join(piece)


@app.get("/ready")
def ready() -> int:
    return 1


@app.get("/whole")
def whole(lines: int) -> PlainTextResponse:
    return PlainTextResponse("".join(make_pieces(lines, 1_000)))


@app.get("/stream")
def stream(lines: int, together: int) -> StreamingResponse:
    return StreamingResponse(make_pieces(lines, together))


def highest_memory(pid: int) -> float:
    """Return the most memory the process ever had, in MB. Works on Linux only."""
    for line in Path(f"/proc/{pid}/status").read_text().splitlines():
        if line.startswith("VmHWM"):
            return int(line.split()[1]) / 1_000
    raise RuntimeError("no memory information")


def ask(path: str) -> tuple[float, float]:
    """Return the milliseconds until the first byte, and until the last."""
    connection = http.client.HTTPConnection("127.0.0.1", PORT, timeout=60)
    start = time.perf_counter()
    connection.request("GET", path)
    response = connection.getresponse()
    response.read(1)
    first = time.perf_counter() - start
    while response.read(65_536):
        pass
    last = time.perf_counter() - start
    connection.close()
    return first * 1_000, last * 1_000


def measure(title: str, path: str) -> None:
    command = [sys.executable, "-m", "uvicorn", "--port", str(PORT)]
    command += ["--log-level", "error", "lessons.lesson_22_streaming.measure:app"]
    server = subprocess.Popen(command, cwd=BACKEND)
    try:
        for _ in range(100):
            try:
                ask("/ready")
                break
            except OSError:
                time.sleep(0.1)
        before = highest_memory(server.pid)
        first, last = ask(path)
        memory = highest_memory(server.pid) - before
        print(f"{title:<34}{first:9.1f} ms{last:11.1f} ms{memory:9.1f} MB")
    finally:
        server.terminate()
        server.wait()


if __name__ == "__main__":
    print(f"{'':<34}{'first byte':>12}{'last byte':>14}{'memory':>12}")
    measure("20,000 lines, one by one", "/stream?lines=20000&together=1")
    measure("20,000 lines, 1,000 together", "/stream?lines=20000&together=1000")
    measure("2,000,000 lines, all at once", "/whole?lines=2000000")
    measure("2,000,000 lines, 1,000 together", "/stream?lines=2000000&together=1000")
