"""Step 1: an index for meanings. Does PostgreSQL really use it?"""

from sqlalchemy import text

from lessons.lesson_91_approximate.library import (
    NEAREST,
    as_text,
    build,
    fill,
    make_vectors,
    practice_texts,
)

if __name__ == "__main__":
    with practice_texts(books=False) as engine:
        fill(engine, make_vectors(5_000))
        print(f"index made in {build(engine):.1f} s")
        explain = text("EXPLAIN " + NEAREST.format(where=""))
        vector = as_text(make_vectors(1, seed=7)[0])
        with engine.connect() as connection:
            for line in connection.execute(explain, {"vector": vector}).scalars():
                print(line[:60])
