"""How long does the visitor wait for the answer?

You only need to run this file. You do not need to understand each line.
"""

import http.client
import os
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

BACKEND = Path(__file__).parents[2]
PORT = 8770


def ask(path: str) -> float:
    start = time.perf_counter()
    connection = http.client.HTTPConnection("127.0.0.1", PORT, timeout=30)
    connection.request("POST", path)
    connection.getresponse().read()
    connection.close()
    return (time.perf_counter() - start) * 1_000


def measure(title: str, app: str, path: str, rounds: int) -> None:
    command = [sys.executable, "-m", "uvicorn", "--port", str(PORT)]
    command += ["--log-level", "critical", f"lessons.lesson_23_background.{app}:app"]
    with tempfile.TemporaryDirectory() as folder:
        server = subprocess.Popen(
            command,
            cwd=folder,  # so that no job lands in your own practice folder
            env=os.environ | {"PYTHONPATH": str(BACKEND)},
            stdout=subprocess.DEVNULL,
        )
        try:
            for _ in range(100):
                try:
                    ask("/ready")
                    break
                except OSError:
                    time.sleep(0.1)
            middle = statistics.median(ask(path) for _ in range(rounds))
            print(f"{title:<32}{middle:9.1f} ms")
        finally:
            server.kill()
            server.wait()


if __name__ == "__main__":
    measure("Send the letter first", "step1_works", "/slow/Asha", 3)
    measure("Background task", "step1_works", "/quick/Asha", 20)
    measure("Write a job down", "web", "/members/Asha", 20)
