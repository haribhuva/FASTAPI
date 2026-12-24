"""The same answers, with few and with many questions.

Run: uv run python -m lessons.lesson_33_loading.measure
"""

import tempfile
import time
from collections.abc import Callable
from statistics import median

from sqlalchemy.orm import Session

from lessons.lesson_33_loading import step2_breaks, step3_better
from lessons.lesson_33_loading.library import listen, open_library


def books_joined(session: Session) -> int:
    books = session.scalars(step2_breaks.BOOKS_WITH_EVERYTHING).unique()
    return sum(len(book.reviews) + len(book.loans) for book in books)


def books_select_in(session: Session) -> int:
    books = session.scalars(step3_better.BOOKS_WITH_EVERYTHING)
    return sum(len(book.reviews) + len(book.loans) for book in books)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        engine = open_library(folder)
        commands = listen(engine)

        def report(name: str, work: Callable[[Session], object]) -> None:
            results = []
            for _ in range(21):
                commands.clear()
                with Session(engine) as session:
                    start = time.perf_counter()
                    work(session)
                    results.append((time.perf_counter() - start) * 1_000)
            print(f"{name:<32}{len(commands):5} questions{median(results):8.1f} ms")

        report("100 loans, one by one", step2_breaks.list_loans_badly)
        report("100 loans, joinedload", step3_better.list_loans)
        report("50 books, two lists joined", books_joined)
        report("50 books, selectinload", books_select_in)
        engine.dispose()
