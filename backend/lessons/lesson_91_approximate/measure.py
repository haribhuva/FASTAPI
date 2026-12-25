"""Speed against accuracy, for 50,000 texts."""

from sqlalchemy import text

from lessons.lesson_91_approximate.library import (
    ask,
    build,
    fill,
    make_vectors,
    practice_texts,
    recall,
    true_answers,
)

if __name__ == "__main__":
    questions = make_vectors(50, seed=7)
    with practice_texts(books=False) as engine:
        fill(engine, make_vectors(50_000))
        with engine.begin() as connection:
            true, needed = true_answers(connection, questions)
        print(f"no index:       {needed:5.1f} ms, finds 100%")
        seconds = build(engine)
        with engine.begin() as connection:
            size = connection.scalar(text("SELECT pg_relation_size('near')"))
            print(f"index: {seconds:.0f} s to make, {size / 1_000_000:.0f} MB")
            for effort in (10, 40, 100, 400):
                connection.execute(text(f"SET LOCAL hnsw.ef_search = {effort}"))
                found, needed = ask(connection, questions)
                share = recall(found, true)
                print(f"ef_search {effort:3}: {needed:6.1f} ms, finds {share:.0%}")
