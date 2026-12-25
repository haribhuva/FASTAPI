"""How much do more copies help? And what does counting together cost?"""

import time
from multiprocessing import get_context
from multiprocessing.synchronize import Lock

from app.limits import Buckets
from app.practice_redis import practice_cache

SECONDS = 2.0
OWN_WORK = 0.004  # what each copy calculates for a visit
IN_THE_DATABASE = 0.002  # work that only one visit at a time can do


def calculate(seconds: float) -> None:
    ends = time.thread_time() + seconds  # counts only our time on the processor
    while time.thread_time() < ends:
        pass


def one_copy(start_at: float, common: Lock | None) -> int:
    time.sleep(max(0, start_at - time.time()))
    ends = time.perf_counter() + SECONDS
    visits = 0
    while time.perf_counter() < ends:
        calculate(OWN_WORK)
        if common is not None:
            with common:
                time.sleep(IN_THE_DATABASE)
        visits += 1
    return visits


def visits_each_second(number: int, with_database: bool) -> int:
    context = get_context("spawn")
    with context.Manager() as manager, context.Pool(number) as pool:
        common = manager.Lock() if with_database else None
        start_at = time.time() + 1.5  # until then, all processes have started
        jobs = [(start_at, common)] * number
        return round(sum(pool.starmap(one_copy, jobs, chunksize=1)) / SECONDS)


def cost_of_counting(buckets: Buckets) -> float:
    """In milliseconds for each visit."""
    start = time.perf_counter()
    for _ in range(2_000):
        buckets.wait_for("asha")
    return (time.perf_counter() - start) / 2_000 * 1000


if __name__ == "__main__":
    print("copies   only own work   with a common database")
    for number in (1, 2, 4, 6):
        alone = visits_each_second(number, with_database=False)
        common = visits_each_second(number, with_database=True)
        print(f"{number:>6}   {alone:>13}   {common:>22}")
    print(f"counting in the memory: {cost_of_counting(Buckets(5, 1)):.4f} ms")
    with practice_cache() as cache:
        together = Buckets(5, 1, shared=cache, name="measure")
        print(f"counting in Redis:      {cost_of_counting(together):.4f} ms")
