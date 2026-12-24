"""Visitors who come at the same moment, and a slow service outside."""

import time
from collections import Counter
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor

from sqlalchemy import Engine, text
from sqlalchemy.exc import SQLAlchemyError

Visit = Callable[[Engine], object]


def ask_other_library(seconds: float = 0.3) -> str:
    """Pretend to ask a slow website. It has nothing to do with our database."""
    time.sleep(seconds)
    return "They have a copy"


def quick_question(engine: Engine) -> None:
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))


def all_at_once(engine: Engine, visit: Visit, visitors: int) -> tuple[Counter, float]:
    """Return what happened to the visitors, and how long the last one waited."""

    def one(_: int) -> str:
        try:
            visit(engine)
        except SQLAlchemyError as error:
            return type(error).__name__
        return "ok"

    start = time.perf_counter()
    with ThreadPoolExecutor(visitors) as pool:
        answers = Counter(pool.map(one, range(visitors)))
    return answers, time.perf_counter() - start
