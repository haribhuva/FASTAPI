"""Step 3: only what is near enough, and only from the same embedder.

This is the real search of the app, with its own tables.
"""

from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy.orm import Session

from app.check_answers import fill, load
from app.database import Base
from app.meaning import FakeEmbedder
from app.passages import nearest
from app.practice_database import practice_database
from lessons.lesson_90_embeddings.step2_breaks import NewEmbedder


@contextmanager
def practice_library() -> Iterator[Session]:
    """The twelve books, and their passages from our embedder."""
    with practice_database() as engine:
        Base.metadata.create_all(engine)
        with Session(engine) as db:
            fill(db, load()[0], FakeEmbedder())
            yield db


def search(db: Session, words: str, embedder: FakeEmbedder) -> list[tuple[str, float]]:
    found = nearest(db, embedder, embedder.question(words), most=3)
    return [(one.title, round(one.similarity, 2)) for one in found]


if __name__ == "__main__":
    old, new = FakeEmbedder(), NewEmbedder()
    with practice_library() as db:
        for words in ("a captain and a whale", "repair the brakes of my car"):
            print(f"{words}: {search(db, words, old)}")
        print("with the new embedder:", search(db, "a captain and a whale", new))
