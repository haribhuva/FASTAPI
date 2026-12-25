"""The twelve books in PostgreSQL, and questions of two kinds."""

from collections.abc import Callable, Iterator
from contextlib import contextmanager

from sqlalchemy.orm import Session

from app.check_answers import fill, load
from app.database import Base
from app.meaning import Embedder, get_embedder
from app.practice_database import practice_database

# Somebody describes what they want.
MEANING = {
    "a boat trip": "Moby-Dick",
    "fairy creature of the night that is scary": "Dracula",
    "cooking for the family": "The Book of Household Management",
    "a wedding at last": "Pride and Prejudice",
    "life with wild animals": "The Jungle Book",
    "an invention that goes through time": "The Time Machine",
}
# Somebody remembers a name or a number.
NAMES = {
    "Baskerville": "The Hound of the Baskervilles",
    "802701": "The Time Machine",
    "Stapleton": "The Hound of the Baskervilles",
    "Shere Khan": "The Jungle Book",
    "Van Helsing": "Dracula",
    "Bennet": "Pride and Prejudice",
}

Search = Callable[[Session, Embedder, str], list[str]]


@contextmanager
def practice_library() -> Iterator[Session]:
    with practice_database() as engine:
        Base.metadata.create_all(engine)
        with Session(engine) as db:
            fill(db, load()[0], get_embedder())
            yield db


def score(
    db: Session, search: Search, questions: dict[str, str], most: int = 1
) -> float:
    """How often is the right book among the first ones?"""
    embedder = get_embedder()
    hits = [
        right in search(db, embedder, words)[:most]
        for words, right in questions.items()
    ]
    return sum(hits) / len(hits)
