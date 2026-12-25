"""Step 1: which books have the closest meaning?"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.meaning import FakeEmbedder
from lessons.lesson_90_embeddings.library import Text, practice_texts


def by_word(db: Session, word: str) -> list[str]:
    """The search from the lessons before: the letters must stand there."""
    question = select(Text.title).where(Text.about.icontains(word, autoescape=True))
    return list(db.scalars(question))


def by_meaning(db: Session, words: str, most: int = 3) -> list[tuple[str, float]]:
    """The smallest distance comes first. 1 - distance is the similarity."""
    distance = Text.meaning.cosine_distance(FakeEmbedder().question(words))
    question = select(Text.title, distance).order_by(distance).limit(most)
    return [(title, round(1 - far, 2)) for title, far in db.execute(question)]


if __name__ == "__main__":
    with practice_texts() as engine, Session(engine) as db:
        print("by word 'boat':   ", by_word(db, "boat"))
        print("by meaning 'boat':", by_meaning(db, "boat"))
