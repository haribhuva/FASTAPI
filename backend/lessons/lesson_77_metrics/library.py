"""Visits of one hour, and a page with three steps."""

import random
import time
from collections.abc import Callable
from contextlib import AbstractContextManager


def an_hour() -> list[tuple[str, float]]:
    """10,000 visits of single books: the path, and the seconds."""
    dice = random.Random(77)
    visits = []
    for _ in range(10_000):
        seconds = dice.uniform(0.01, 0.04)
        if dice.random() < 0.02:
            seconds = dice.uniform(1.0, 2.0)
        visits.append((f"/books/{dice.randrange(5_000)}", seconds))
    return visits


Span = Callable[[str], AbstractContextManager]


def borrow_page(span: Span) -> None:
    """Three steps. One of them is much slower than anybody thinks."""
    with span("borrow"):
        with span("check login"):
            time.sleep(0.010)
        with span("lend the book"):
            with span("lock member"):
                time.sleep(0.120)
            with span("save loan"):
                time.sleep(0.005)
        with span("make answer"):
            time.sleep(0.002)
