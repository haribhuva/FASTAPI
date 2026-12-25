"""The twelve books of our test set, ready for questions. No PostgreSQL needed."""

from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.check_answers import fill, load
from app.database import Base, make_engine
from app.meaning import FakeEmbedder

# A few words that only the right passage has.
PROOF = {
    "Which captain hunts a white whale?": "white whale",
    "Who was the murderer in the story with the dog on the moor?": "is the murderer",
    "How can one fight a vampire?": "garlic",
    "What killed the creatures from Mars?": "bacteria",
    "Who teaches Mowgli the law of the jungle?": "Baloo",
    "What does the orphan find in Yorkshire?": "locked garden",
    "Why does Alice become so small?": "bottle",
    "Do you have soup recipes?": "900 recipes",
}


@contextmanager
def practice_library() -> Iterator[Session]:
    engine = make_engine("sqlite://", poolclass=StaticPool)
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        fill(db, load()[0], FakeEmbedder())
        yield db
    engine.dispose()
