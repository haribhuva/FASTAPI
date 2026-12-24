"""How slow is slow enough, and what do many logins at once need?

Run: uv run python -m lessons.lesson_53_passwords.measure
"""

import resource
import subprocess
import sys
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor

from lessons.lesson_53_passwords.step2_breaks import quick_hash
from lessons.lesson_53_passwords.step3_better import NOBODY, hasher


def each(job: Callable[[], object], times: int) -> float:
    """Return the milliseconds of one job."""
    start = time.perf_counter()
    for _ in range(times):
        job()
    return (time.perf_counter() - start) / times * 1000


def logins(together: int, how_many: int = 40) -> None:
    """Check many passwords, but only some of them at the same moment."""
    start = time.perf_counter()
    with ThreadPoolExecutor(together) as pool:
        list(
            pool.map(lambda _: hasher.verify("a wrong guess", NOBODY), range(how_many))
        )
    needed = time.perf_counter() - start
    # Linux counts in kilobytes.
    most = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    print(f"{together:2} at once: {how_many / needed:4.0f} each second, {most:5.0f} MB")


if __name__ == "__main__":
    if len(sys.argv) == 2:
        logins(int(sys.argv[1]))
        raise SystemExit
    quick = each(lambda: quick_hash("Summer2026!"), 100_000)
    slow = each(lambda: hasher.hash("Summer2026!"), 20)
    print(f"SHA-256: {quick:.4f} ms, so {1000 / quick:11,.0f} guesses each second")
    print(f"Argon2:  {slow:.4f} ms, so {1000 / slow:11,.0f} guesses each second")
    # A new process for each, so that the memory is measured alone.
    for together in (1, 2, 4, 8, 40):
        subprocess.run([sys.executable, "-m", __spec__.name, str(together)], check=True)
