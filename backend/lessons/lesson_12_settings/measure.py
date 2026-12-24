"""Compare reading the settings for each request with reading them once.

You only need to run this file. You do not need to understand each line.
"""

import os
import statistics
import sys
import tempfile
import time
from collections.abc import Callable
from pathlib import Path

# Lets this file find the lesson's code when it is run directly.
sys.path.insert(0, str(Path(__file__).parents[2]))

from lessons.lesson_12_settings.step3_better import (  # noqa: E402
    Settings,
    get_settings,
)

REPEATS = 500


def middle_time(work: Callable[[], object]) -> float:
    times = []
    for _ in range(9):
        start = time.perf_counter()
        for _ in range(REPEATS):
            work()
        times.append((time.perf_counter() - start) / REPEATS * 1_000_000)
    return statistics.median(times)


with tempfile.TemporaryDirectory() as folder:
    # A practice .env, so that your own file is never read here.
    os.chdir(folder)
    Path(".env").write_text("LIBRARY_API_KEY=not-a-real-key-1234567890\n")
    every_time = middle_time(Settings)
    once = middle_time(get_settings)
    os.chdir("/")

print(f"Read the file every time: {every_time:9.2f} microseconds")
print(f"Read it once:             {once:9.2f} microseconds")
