"""Step 1: helper threads let many visitors wait at the same time."""

import time
from concurrent.futures import ThreadPoolExecutor


def ask_old_service(number: int) -> str:
    """A blocking tool. It waits half a second."""
    time.sleep(0.5)
    return f"answer {number}"


def ask_with_threads(visitors: int, threads: int) -> float:
    """Serve all visitors with this many helper threads, and return the seconds."""
    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=threads) as pool:
        list(pool.map(ask_old_service, range(visitors)))
    return time.perf_counter() - start


if __name__ == "__main__":
    for visitors in (1, 40, 41, 80, 120):
        seconds = ask_with_threads(visitors, threads=40)
        print(f"{visitors:4} visitors, 40 threads: {seconds:.1f} seconds")
