"""A slow question, a small cache in memory, and a crowd that comes at once."""

import threading
import time
from collections.abc import Callable

SLOW = 0.2


class Database:
    """It counts how often it is asked."""

    def __init__(self) -> None:
        self.asked = 0
        self.lock = threading.Lock()

    def best_books(self) -> str:
        with self.lock:
            self.asked += 1
        time.sleep(SLOW)
        return "Emma, Dune, Kim"


class Memory:
    """Like Redis, but only in this program, so that the lesson needs no server."""

    def __init__(self) -> None:
        self.answers: dict[str, tuple[str, float]] = {}

    def get(self, key: str) -> str | None:
        answer, ends = self.answers.get(key, ("", 0.0))
        return answer if time.monotonic() < ends else None

    def set(self, key: str, answer: str, seconds: float) -> None:
        self.answers[key] = (answer, time.monotonic() + seconds)


def crowd(visit: Callable[[], object], visitors: int = 50) -> float:
    """Let all visitors come at the same moment. Return the longest wait in seconds."""
    start_together = threading.Barrier(visitors)
    waited = []

    def come() -> None:
        start_together.wait()
        start = time.perf_counter()
        visit()
        waited.append(time.perf_counter() - start)

    threads = [threading.Thread(target=come) for _ in range(visitors)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return max(waited)
