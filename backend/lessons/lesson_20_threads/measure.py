"""Measure a full thread pool, and work in threads and in processes.

You only need to run this file. You do not need to understand each line.
"""

import http.client
import statistics
import subprocess
import sys
import threading
import time
from concurrent.futures import Executor, ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

BACKEND = Path(__file__).parents[2]
PORT = 8766


def ask(path: str, method: str = "GET") -> tuple[float, str]:
    """Ask once, and return the time in milliseconds and the answer."""
    start = time.perf_counter()
    connection = http.client.HTTPConnection("127.0.0.1", PORT, timeout=60)
    connection.request(method, path)
    response = connection.getresponse()
    text = response.read().decode()
    connection.close()
    assert response.status == 200
    return (time.perf_counter() - start) * 1_000, text


def with_server(step: str) -> None:
    command = [sys.executable, "-m", "uvicorn", "--port", str(PORT)]
    command += ["--log-level", "error", f"lessons.lesson_20_threads.{step}:app"]
    server = subprocess.Popen(command, cwd=BACKEND)
    try:
        for _ in range(100):
            try:
                ask("/quick")
                break
            except OSError:
                time.sleep(0.1)
        visitors = [threading.Thread(target=ask, args=("/slow",)) for _ in range(100)]
        for visitor in visitors:
            visitor.start()
        time.sleep(0.3)
        quick = ask("/quick")[0]
        for visitor in visitors:
            visitor.join()
        with ThreadPoolExecutor(10) as pool:
            answers = list(pool.map(lambda _: ask("/borrow", "POST")[1], range(10)))
        lent = sum("Enjoy" in answer for answer in answers)
        print(f"{step}: quick page {quick:7.1f} ms, last copy lent {lent} times")
    finally:
        server.terminate()
        server.wait()


def add_up(limit: int) -> int:
    total = 0
    for number in range(limit):
        total += number
    return total


def four_counts(pool: Executor) -> float:
    list(pool.map(add_up, [1] * 4))  # start the workers before measuring
    times = []
    for _ in range(3):
        start = time.perf_counter()
        list(pool.map(add_up, [10_000_000] * 4))
        times.append(time.perf_counter() - start)
    return statistics.median(times)


if __name__ == "__main__":
    print("A quick page while 100 visitors use the slow one:")
    with_server("step2_breaks")
    with_server("step3_better")
    print("Four long counts:")
    start = time.perf_counter()
    for _ in range(4):
        add_up(10_000_000)
    print(f"one after another: {time.perf_counter() - start:.2f} seconds")
    with ThreadPoolExecutor(4) as threads:
        print(f"4 threads:         {four_counts(threads):.2f} seconds")
    with ProcessPoolExecutor(4) as processes:
        print(f"4 processes:       {four_counts(processes):.2f} seconds")
