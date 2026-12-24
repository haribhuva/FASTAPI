"""How much memory does the server need for one upload of 100 MB?

You only need to run this file. You do not need to understand each line.
"""

import http.client
import os
import shutil
import subprocess
import sys
import tempfile
import time
from collections.abc import Iterator
from pathlib import Path

from fastapi import FastAPI, UploadFile

BACKEND = Path(__file__).parents[2]
PORT = 8767
PIECE = b"x" * 1_000_000
PIECES = 100

app = FastAPI()


@app.get("/ready")
def ready() -> int:
    return 1


@app.post("/whole")
def whole(cover: UploadFile) -> int:
    with tempfile.TemporaryFile() as target:
        return target.write(cover.file.read())


@app.post("/pieces")
def pieces(cover: UploadFile) -> int:
    with tempfile.TemporaryFile() as target:
        shutil.copyfileobj(cover.file, target)
        return target.tell()


def ask(
    method: str, path: str, body: object = None, headers: dict | None = None
) -> str:
    connection = http.client.HTTPConnection("127.0.0.1", PORT, timeout=60)
    connection.request(method, path, body, headers or {})
    answer = connection.getresponse().read().decode()
    connection.close()
    return answer


def upload(path: str) -> None:
    start = (
        b"--the-border\r\nContent-Disposition: form-data; "
        b'name="cover"; filename="a.png"\r\n\r\n'
    )
    end = b"\r\n--the-border--\r\n"

    def body() -> Iterator[bytes]:
        yield start
        for _ in range(PIECES):
            yield PIECE
        yield end

    size = len(start) + len(PIECE) * PIECES + len(end)
    headers = {
        "Content-Type": "multipart/form-data; boundary=the-border",
        "Content-Length": str(size),
    }
    assert ask("POST", path, body(), headers) == str(len(PIECE) * PIECES)


def highest_memory(pid: int) -> float:
    """Return the most memory the process ever had, in MB. Works on Linux only."""
    for line in Path(f"/proc/{pid}/status").read_text().splitlines():
        if line.startswith("VmHWM"):
            return int(line.split()[1]) / 1_000
    raise RuntimeError("no memory information")


def measure(path: str) -> float:
    command = [sys.executable, "-m", "uvicorn", "--port", str(PORT)]
    command += ["--log-level", "error", "lessons.lesson_21_uploads.measure:app"]
    server = subprocess.Popen(command, cwd=BACKEND, env=os.environ)
    try:
        for _ in range(100):
            try:
                ask("GET", "/ready")
                break
            except OSError:
                time.sleep(0.1)
        before = highest_memory(server.pid)
        upload(path)
        return highest_memory(server.pid) - before
    finally:
        server.terminate()
        server.wait()


if __name__ == "__main__":
    print(f"One file at once: {measure('/whole'):6.1f} MB more memory")
    print(f"In pieces:        {measure('/pieces'):6.1f} MB more memory")
