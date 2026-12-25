"""How long does it take to compare a question with every text?"""

import statistics
import time

from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session

from lessons.lesson_90_embeddings.library import (
    Text,
    fill,
    make_vectors,
    practice_texts,
)


def typical_time(engine: Engine, questions: int = 20) -> float:
    """The median in milliseconds, for the ten nearest texts."""
    times = []
    with Session(engine) as db:
        for vector in make_vectors(questions, seed=7):
            distance = Text.meaning.cosine_distance(vector)
            start = time.perf_counter()
            db.execute(select(Text.id).order_by(distance).limit(10)).all()
            times.append(time.perf_counter() - start)
    return statistics.median(times) * 1000


if __name__ == "__main__":
    with practice_texts(books=False) as engine:
        there = 0
        for count in (1_000, 10_000, 100_000):
            fill(engine, make_vectors(count - there, seed=count), first=there)
            there = count
            with Session(engine) as db:
                size = db.scalar(select(func.pg_total_relation_size("texts")))
            print(
                f"{count:7,} texts, {size / 1_000_000:4.0f} MB: "
                f"{typical_time(engine):6.1f} ms"
            )
