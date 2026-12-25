"""Step 2: always an answer, and numbers that do not belong together.

DO NOT USE IN PRODUCTION.
"""

from collections.abc import Sequence

from sqlalchemy.orm import Session

from app.meaning import FakeEmbedder, Numbers
from lessons.lesson_90_embeddings.library import add_books, practice_texts
from lessons.lesson_90_embeddings.step1_works import by_meaning


class NewEmbedder(FakeEmbedder):
    """Just as good as the old one. But its numbers stand in another order."""

    name = "fake-2"

    def passages(self, texts: Sequence[str]) -> list[Numbers]:
        return [numbers[::-1] for numbers in super().passages(texts)]


if __name__ == "__main__":
    with practice_texts() as engine, Session(engine) as db:
        print("brakes of my car:", by_meaning(db, "repair the brakes of my car"))
    with practice_texts(books=False) as engine, Session(engine) as db:
        # Half of the books were read before the change, and half after it.
        add_books(db, NewEmbedder(), slice(0, 6))
        add_books(db, FakeEmbedder(), slice(6, 12))
        print("whale:", by_meaning(db, "a captain and a whale"))
