"""A small table with texts and their meanings, in PostgreSQL."""

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

import numpy as np
from pgvector.psycopg import register_vector
from pgvector.sqlalchemy import Vector
from sqlalchemy import Engine, String, text
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from app.check_answers import load
from app.meaning import Embedder, FakeEmbedder
from app.practice_database import practice_database

NUMBERS = 384


class Base(DeclarativeBase):
    pass


class Text(Base):
    __tablename__ = "texts"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    about: Mapped[str]
    meaning: Mapped[Any] = mapped_column(Vector(NUMBERS))


def add_books(db: Session, embedder: Embedder, part: slice = slice(None)) -> None:
    """The twelve books of our test set, or a part of them."""
    books = load()[0][part]
    meanings = embedder.passages([book["about"] for book in books])
    for book, meaning in zip(books, meanings, strict=True):
        db.add(Text(title=book["title"], about=book["about"], meaning=meaning))
    db.commit()


@contextmanager
def practice_texts(books: bool = True) -> Iterator[Engine]:
    with practice_database() as engine:
        with engine.begin() as connection:
            connection.execute(text("CREATE EXTENSION vector"))
        Base.metadata.create_all(engine)
        if books:
            with Session(engine) as db:
                add_books(db, FakeEmbedder())
        yield engine


def make_vectors(count: int, topics: int = 200, seed: int = 90) -> np.ndarray:
    """Vectors as real texts have them: they stand in groups, one for each topic."""
    dice = np.random.default_rng(seed)
    centres = np.random.default_rng(1).normal(size=(topics, NUMBERS))
    rows = centres[dice.integers(topics, size=count)]
    rows = rows + dice.normal(scale=0.7, size=rows.shape)
    return (rows / np.linalg.norm(rows, axis=1, keepdims=True)).astype(np.float32)


def fill(engine: Engine, vectors: np.ndarray, first: int = 0) -> None:
    """COPY is the quickest way to bring in many rows (lesson 34)."""
    with engine.begin() as connection:
        driver = connection.connection.driver_connection
        register_vector(driver)  # so that psycopg knows this type
        cursor = driver.cursor()
        with cursor.copy(
            "COPY texts (id, title, about, meaning) FROM STDIN (FORMAT BINARY)"
        ) as copy:
            copy.set_types(["int4", "varchar", "varchar", "vector"])
            for number, vector in enumerate(vectors, start=first + 1):
                copy.write_row((number, f"Text {number}", "", vector))
    with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as line:
        line.execute(text("VACUUM ANALYZE texts"))
