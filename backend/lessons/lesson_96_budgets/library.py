"""A practice library in a file, so that many threads can work in it at once."""

import tempfile
from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy.orm import Session, sessionmaker

from app.add_examples import add_examples
from app.database import Base, make_engine
from app.llm import Prompt

Factory = sessionmaker[Session]

# It may write 1,000 tokens. With Opus 5.6, these cost 2 cents.
QUESTION = Prompt(
    "Be kind.",
    [{"role": "user", "content": "Tell me about Dune"}],
    most_tokens=1_000,
)


@contextmanager
def practice_library() -> Iterator[Factory]:
    with tempfile.TemporaryDirectory() as folder:
        engine = make_engine(f"sqlite:///{folder}/library.db")
        Base.metadata.create_all(engine)
        new_session = sessionmaker(engine, expire_on_commit=False)
        with new_session() as db:
            add_examples(db)
        yield new_session
        engine.dispose()
