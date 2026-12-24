"""Start a real server, make one slow request, and time quick ones beside it.

You only need to run this file. You do not need to understand each line.
"""

import http.client
import statistics
import subprocess
import sys
import threading
import time
from pathlib import Path

BACKEND = Path(__file__).parents[2]
PORT = 8765
STEPS = {
    "async def, polite wait": ("step1_works", "/slow"),
    "async def, blocking": ("step2_breaks", "/slow"),
    "def, blocking": ("step3_better", "/slow"),
    "async def, thread": ("step3_better", "/slow-mixed"),
}


def ask(path: str) -> float:
    """Ask once, and return the time in milliseconds."""
    start = time.perf_counter()
    connection = http.client.HTTPConnection("127.0.0.1", PORT, timeout=30)
    connection.request("GET", path)
    response = connection.getresponse()
    response.read()
    connection.close()
    assert response.status == 200
    return (time.perf_counter() - start) * 1_000


def wait_until_ready() -> None:
    for _ in range(100):
        try:
            ask("/quick")
            return
        except OSError:
            time.sleep(0.1)
    raise RuntimeError("the server did not start")


def measure(step: str, slow_path: str) -> list[float]:
    server = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            f"lessons.lesson_19_blocking.{step}:app",
            "--port",
            str(PORT),
            "--log-level",
            "error",
        ],
        cwd=BACKEND,
    )
    try:
        wait_until_ready()
        slow = threading.Thread(target=ask, args=(slow_path,))
        slow.start()
        time.sleep(0.2)
        times = [ask("/quick") for _ in range(20)]
        slow.join()
        return times
    finally:
        server.terminate()
        server.wait()


if __name__ == "__main__":
    print("Twenty quick requests while one slow request is running:")
    for name, (step, slow_path) in STEPS.items():
        times = measure(step, slow_path)
        print(
            f"{name:<24} middle {statistics.median(times):6.1f} ms"
            f"   longest {max(times):8.1f} ms"
        )
