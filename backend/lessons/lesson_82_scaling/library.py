"""A small app that can keep its facts in its own memory, or in Redis for all copies."""

import http.client
import os
import secrets
import subprocess
import sys
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException

from app.cache import Cache, connect
from app.limits import Buckets
from app.settings import get_settings

BACKEND = Path(__file__).parents[2]
# With a prefix, all copies share the facts below this name in Redis.
PREFIX = os.environ.get("SHARED_PREFIX", "")
shared = Cache(connect(get_settings().redis_url) if PREFIX else None, prefix=PREFIX)
logins: dict[str, str] = {}
buckets = Buckets(5, 0.01, shared=shared, name="visits")
app = FastAPI()


@app.post("/login")
def login(name: str) -> str:
    ticket = secrets.token_urlsafe(8)
    if shared.client:
        shared.client.set(f"{PREFIX}login:{ticket}", name, ex=60)
    else:
        logins[ticket] = name
    return ticket


@app.get("/me")
def me(ticket: str) -> str:
    if shared.client:
        name = shared.client.get(f"{PREFIX}login:{ticket}")
    else:
        name = logins.get(ticket)
    if name is None:
        raise HTTPException(401)
    return name


@app.get("/limited")
def limited() -> str:
    if buckets.wait_for("one visitor") > 0:
        raise HTTPException(429)
    return "welcome"


@app.get("/ready")
def ready() -> str:
    return "yes"


def ask(port: int, path: str, method: str = "GET") -> tuple[int, str]:
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    try:
        connection.request(method, path)
        response = connection.getresponse()
        return response.status, response.read().decode().strip('"')
    finally:
        connection.close()


class Copies:
    """Several copies of the app. Each visit goes to the next one, as with a proxy."""

    def __init__(self, ports: list[int], shared_prefix: str = "") -> None:
        self.ports = ports
        self.environment = {**os.environ, "SHARED_PREFIX": shared_prefix}
        self.turn = 0

    def start(self) -> None:
        name = "lessons.lesson_82_scaling.library:app"
        command = [sys.executable, "-m", "uvicorn", name, "--log-level", "critical"]
        self.processes = [
            subprocess.Popen(
                [*command, "--port", str(port)], cwd=BACKEND, env=self.environment
            )
            for port in self.ports
        ]
        for port in self.ports:
            self.wait_until_ready(port)

    def wait_until_ready(self, port: int) -> None:
        ends = time.monotonic() + 15
        while time.monotonic() < ends:
            try:
                ask(port, "/ready")
            except OSError:
                time.sleep(0.05)
            else:
                return
        raise TimeoutError(f"nobody answers on port {port}")

    def stop(self) -> None:
        for process in self.processes:
            process.terminate()
        for process in self.processes:
            process.wait()

    def __enter__(self) -> Copies:
        self.start()
        return self

    def __exit__(self, *error: object) -> None:
        self.stop()

    def visit(self, path: str, method: str = "GET") -> tuple[int, str]:
        self.turn += 1
        return ask(self.ports[self.turn % len(self.ports)], path, method)


def try_it(copies: Copies) -> tuple[list[int], int]:
    """Log in once and visit six times. Then try the door with the limit 20 times."""
    ticket = copies.visit("/login?name=Asha", "POST")[1]
    visits = [copies.visit(f"/me?ticket={ticket}")[0] for _ in range(6)]
    limited = [copies.visit("/limited")[0] for _ in range(20)]
    return visits, limited.count(200)
