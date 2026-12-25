"""How long do visitors wait, while others ask the model?"""

import os
import socket
import statistics
import subprocess
import sys
import tempfile
import time
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path

import httpx2

from lessons.lesson_85_serving_ml.library import save, train


@contextmanager
def running(app: str, file: Path) -> Iterator[str]:
    """Start the app as a program of its own, and stop it at the end."""
    with socket.socket() as line:
        line.bind(("127.0.0.1", 0))
        port = line.getsockname()[1]
    command = [sys.executable, "-m", "uvicorn", app, "--port", str(port)]
    server = subprocess.Popen(
        [*command, "--log-level", "warning"],
        env=os.environ | {"REVIEW_MODEL": str(file)},
    )
    address = f"http://127.0.0.1:{port}"
    try:
        for _ in range(400):
            try:
                httpx2.get(f"{address}/hello")
                break
            except httpx2.TransportError:
                time.sleep(0.1)
        yield address
    finally:
        server.terminate()
        server.wait()


def p95(times: list[float]) -> float:
    return statistics.quantiles(times, n=20)[-1] * 1000


def visit(address: str, moods: int = 400) -> tuple[float, float, float]:
    """8 visitors ask the model. Meanwhile somebody only says hello."""
    review = {"text": "a wonderful and funny book"}

    def ask(client: httpx2.Client) -> float:
        start = time.perf_counter()
        client.post(f"{address}/mood", json=review).raise_for_status()
        return time.perf_counter() - start

    with httpx2.Client() as client, ThreadPoolExecutor(8) as pool:
        began = time.perf_counter()
        work = [pool.submit(ask, client) for _ in range(moods)]
        hellos = []
        while not all(one.done() for one in work):
            start = time.perf_counter()
            client.get(f"{address}/hello")
            hellos.append(time.perf_counter() - start)
            time.sleep(0.005)
        seconds = time.perf_counter() - began
        moods_took = [one.result() for one in work]
    return moods / seconds, p95(moods_took), p95(hellos)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        file = Path(folder) / "reviews.npz"
        save(train(), file)
        for step in ("step2_breaks", "step3_better"):
            with running(f"lessons.lesson_85_serving_ml.{step}:app", file) as address:
                each_second, mood, hello = visit(address)
            print(
                f"{step}: {each_second:.0f} moods each second, "
                f"p95 mood {mood:.0f} ms, p95 hello {hello:.0f} ms"
            )
