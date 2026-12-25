"""Small copies of an app in different versions, a front door, and a crowd."""

import http.client
import os
import subprocess
import sys
import threading
import time
from collections import Counter
from pathlib import Path

from fastapi import FastAPI, HTTPException

BACKEND = Path(__file__).parents[2]
VERSION = os.environ.get("VERSION", "1")
app = FastAPI()


@app.get("/")
def answer() -> str:
    time.sleep(0.02)
    return VERSION


@app.get("/ready")
def ready() -> str:
    """Version "broken" starts, but it cannot serve anybody."""
    if VERSION == "broken":
        raise HTTPException(503)
    return "yes"


def ask(port: int, path: str = "/") -> str:
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    try:
        connection.request("GET", path)
        response = connection.getresponse()
        body = response.read().decode().strip('"')
        return body if response.status == 200 else f"error {response.status}"
    finally:
        connection.close()


class Copy:
    """One running copy of the app, in a process of its own."""

    def __init__(self, version: str, port: int) -> None:
        self.port = port
        name = "lessons.lesson_80_release.library:app"
        command = [sys.executable, "-m", "uvicorn", name, "--port", str(port)]
        self.process = subprocess.Popen(
            [*command, "--log-level", "critical"],
            cwd=BACKEND,
            env={**os.environ, "VERSION": version},
        )

    def is_ready(self, seconds: float = 5) -> bool:
        ends = time.monotonic() + seconds
        while time.monotonic() < ends:
            try:
                if ask(self.port, "/ready") == "yes":
                    return True
            except OSError:
                pass
            time.sleep(0.05)
        return False

    def stop(self) -> None:
        self.process.terminate()
        self.process.wait()


class Door:
    """The proxy: it gives each visitor to one of the copies, in turn."""

    def __init__(self) -> None:
        self.copies: list[Copy] = []
        self.turn = 0

    def visit(self) -> str:
        """Try each copy once. If nobody answers, the visitor sees an error."""
        copies = list(self.copies)
        self.turn += 1
        for number in range(len(copies)):
            copy = copies[(self.turn + number) % len(copies)]
            try:
                return ask(copy.port)
            except ConnectionRefusedError:
                continue
            except OSError, http.client.HTTPException:
                return "cut off"
        return "nobody there"


class Crowd:
    """Visitors who come all the time, while you put a new version in place."""

    def __init__(self, door: Door) -> None:
        self.door = door
        self.answers: list[str] = []
        self.go_on = True
        self.threads = [threading.Thread(target=self.come) for _ in range(4)]

    def come(self) -> None:
        while self.go_on:
            self.answers.append(self.door.visit())
            time.sleep(0.01)

    def __enter__(self) -> Crowd:
        for thread in self.threads:
            thread.start()
        time.sleep(0.5)
        return self

    def __exit__(self, *error: object) -> None:
        time.sleep(0.5)
        self.go_on = False
        for thread in self.threads:
            thread.join()

    def count(self) -> dict[str, int]:
        return dict(Counter(self.answers))
