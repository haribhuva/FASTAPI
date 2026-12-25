"""Step 1: describe many waiting times with a few honest numbers."""

import math
from collections.abc import Sequence

from lessons.lesson_70_latency.library import ordinary_day


def percentile(times: Sequence[float], percent: float) -> float:
    """Return the time within which so many percent of all visitors were served."""
    if not times:
        raise ValueError("there are no times to describe")
    if not 0 < percent <= 100:
        raise ValueError("percent must be above 0, and at most 100")
    in_order = sorted(times)
    place = math.ceil(len(in_order) * percent / 100)
    return in_order[place - 1]  # Python counts from 0


if __name__ == "__main__":
    times = ordinary_day()
    for percent in (50, 95, 99):
        print(f"p{percent}: {percentile(times, percent):7.1f} ms")
    print(f"max: {max(times):7.1f} ms")
