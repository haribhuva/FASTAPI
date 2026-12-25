"""What does one bad request cost us, before and after the repair? Half a minute."""

import time

from sqlalchemy import Engine, select

from app.ai_text import without_links
from app.models import Book
from lessons.lesson_100_load_test.library import LARGE, practice_library
from lessons.lesson_101_review.step2_breaks import seconds_for


def search(engine: Engine, word: str) -> float:
    """The middle of five searches, in milliseconds."""
    question = select(Book.id).where(Book.title.icontains(word, autoescape=True))
    times = []
    with engine.connect() as connection:
        for _ in range(5):
            start = time.perf_counter()
            connection.execute(question.order_by(Book.id).limit(10)).all()
            times.append((time.perf_counter() - start) * 1000)
    return sorted(times)[2]


def main() -> None:
    print("letters   old filter   new filter")
    for letters in (1_000, 2_000, 4_000, 8_000):
        old = seconds_for(letters) * 1000
        start = time.perf_counter()
        without_links("a" * letters)
        new = (time.perf_counter() - start) * 1000
        print(f"{letters:7} {old:9.1f} ms {new:9.1f} ms")
    with practice_library(LARGE) as engine:
        for word in ("zq", "zqx"):
            print(f"search for {word!r}: {search(engine, word):.1f} ms")


if __name__ == "__main__":
    main()
