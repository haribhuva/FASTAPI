"""60 visitors ask a slow model. What happens to somebody who only wants the books?"""

import os
import socket
import subprocess
import sys
import time
from collections import Counter
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager

import httpx2

from app.pretend_claude import pretend_claude

VISITORS = 60


@contextmanager
def running(app: str, **settings: str) -> Iterator[str]:
    """Start an app as a program of its own, and stop it at the end."""
    with socket.socket() as line:
        line.bind(("127.0.0.1", 0))
        port = line.getsockname()[1]
    command = [sys.executable, "-m", "uvicorn", app, "--port", str(port)]
    server = subprocess.Popen(
        [*command, "--log-level", "error"], env=os.environ | settings
    )
    address = f"http://127.0.0.1:{port}"
    try:
        for _ in range(400):
            try:
                httpx2.get(f"{address}/books")
                break
            except httpx2.TransportError:
                time.sleep(0.1)
        yield address
    finally:
        server.terminate()
        server.wait()


def visit(step: str, seconds: float) -> tuple[Counter[int], float]:
    """The answers of all visitors, and how long the visitor for the books waited."""
    with pretend_claude() as claude:
        claude.seconds = seconds
        name = f"lessons.lesson_87_calling_llm.{step}:app"
        limits = httpx2.Limits(max_connections=VISITORS + 1)
        with (
            running(name, PRETEND_ADDRESS=claude.address) as address,
            httpx2.Client(timeout=60, limits=limits) as client,
            httpx2.Client(timeout=60) as reader,
            ThreadPoolExecutor(VISITORS) as pool,
        ):

            def ask(_: int) -> int:
                question = {"question": "Which book is good?"}
                return client.get(f"{address}/ask", params=question).status_code

            work = [pool.submit(ask, number) for number in range(VISITORS)]
            time.sleep(0.7)
            start = time.perf_counter()
            reader.get(f"{address}/books").raise_for_status()
            waited = time.perf_counter() - start
            return Counter(one.result() for one in work), waited


if __name__ == "__main__":
    for step in ("step2_breaks", "step3_better"):
        statuses, waited = visit(step, seconds=5)
        print(f"{step}: {dict(statuses)}, the books came after {waited * 1000:.0f} ms")
