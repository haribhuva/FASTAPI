"""Step 2: search near, and then throw away. DO NOT USE IN PRODUCTION."""

from sqlalchemy import text

from lessons.lesson_91_approximate.library import (
    ask,
    build,
    fill,
    make_vectors,
    practice_texts,
)

RARE = "WHERE id % 100 = 0"  # as if only one of 100 books were for children
# Until pgvector 0.8, this was the normal way. Since 1.0, one must ask for it.
STOP_EARLY = "SET LOCAL hnsw.iterative_scan = off"


def rare_rows(setting: str, count: int = 20_000) -> list[int]:
    """How many of the 10 wished rows come back for each question?"""
    with practice_texts(books=False) as engine:
        fill(engine, make_vectors(count))
        build(engine)
        with engine.begin() as connection:
            # In a small table, PostgreSQL would rather read all rows and sort them.
            connection.execute(text("SET LOCAL enable_sort = off"))
            connection.execute(text(setting))
            answers, _ = ask(connection, make_vectors(10, seed=7), RARE)
    return [len(answer) for answer in answers]


if __name__ == "__main__":
    print("rows for each question:", rare_rows(STOP_EARLY))
