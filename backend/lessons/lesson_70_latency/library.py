"""Waiting times of an ordinary day, and a server that stops for a moment."""

import random
from collections.abc import Callable


def ordinary_day() -> list[float]:
    """1,000 answers in milliseconds. Most are quick, and 2 of 100 are very slow."""
    dice = random.Random(70)  # always the same numbers, so the output is the same
    quick = [dice.uniform(15, 25) for _ in range(980)]
    slow = [dice.uniform(1_500, 2_500) for _ in range(20)]
    times = quick + slow
    dice.shuffle(times)
    return times


class PretendServer:
    """One clerk. Each answer needs 10 ms, but from second 2 to 4 the clerk is away.

    It uses no real time. It only calculates when each answer would be ready.
    """

    def __init__(self) -> None:
        self.free_at = 0.0

    def answer(self, arrives: float) -> float:
        """Return the moment at which this visitor has the answer, in seconds."""
        begins = max(arrives, self.free_at)
        if 2 <= begins < 4:
            begins = 4.0
        self.free_at = begins + 0.010
        return self.free_at


Answer = Callable[[float], float]
