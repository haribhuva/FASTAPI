"""Cut what we know about books into passages, and find them by meaning.

Lesson 90 explains the search, and lesson 92 the passages.
"""

import math
import re
from dataclasses import dataclass

from sqlalchemy import delete, select
from sqlalchemy.orm import Session, undefer

from app.meaning import Embedder, Numbers, get_embedder
from app.models import Book, JobFacts, Passage

LONGEST = 400  # letters in one passage, if its sentences allow it


@dataclass(frozen=True)
class Found:
    """A passage that fits a question, and how well: 1 is the same meaning."""

    book_id: int
    title: str
    author: str
    text: str
    similarity: float


def cut(text: str, longest: int = LONGEST) -> list[str]:
    """Cut between sentences, never inside. The last sentence is repeated.

    So a thought that goes over the border is whole in at least one of them.
    """
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    pieces: list[list[str]] = [[]]
    for sentence in filter(None, sentences):
        now = pieces[-1]
        if now and len(" ".join([*now, sentence])) > longest:
            repeated = now[-1:] if len(now) > 1 else []
            pieces.append([*repeated, sentence])
        else:
            now.append(sentence)
    return [" ".join(piece) for piece in pieces if piece]


def make_passages(title: str, author: str, about: str) -> list[str]:
    """Every passage says which book it is about. Alone, "He sails north" says little.

    A book without a text still gets one passage, so that it can be found.
    """
    name = f"{title} by {author}."
    return [f"{name} {piece}" for piece in cut(about)] or [name]


def read_book(db: Session, facts: JobFacts) -> None:
    """A job (lesson 83): make the passages of one book new."""
    embedder = get_embedder()
    question = (
        select(Book).where(Book.id == facts["book_id"]).options(undefer(Book.about))
    )
    book = db.scalar(question)
    if book is None:
        return
    known = (book.title, book.author, book.about)
    db.rollback()  # no open transaction during the slow part (lesson 46)
    texts = make_passages(*known)
    meanings = embedder.passages(texts)
    book = db.scalar(
        question.with_for_update(), execution_options={"populate_existing": True}
    )
    if book is None or (book.title, book.author, book.about) != known:
        return  # changed meanwhile. That change has brought its own job
    db.execute(delete(Passage).where(Passage.book_id == book.id))
    db.add_all(
        Passage(
            book_id=book.id,
            made_by=embedder.name,
            place=place,
            text=text,
            meaning=meaning,
        )
        for place, (text, meaning) in enumerate(zip(texts, meanings, strict=True))
    )


def similarity(one: Numbers, other: Numbers) -> float:
    """The cosine: 1 in the same direction, 0 if they have nothing in common."""
    product = sum(a * b for a, b in zip(one, other, strict=True))
    return product / (math.hypot(*one) * math.hypot(*other))


def nearest(
    db: Session, embedder: Embedder, meaning: Numbers, most: int
) -> list[Found]:
    """The passages with the closest meaning, but none that is too far away."""
    columns = (Passage.book_id, Book.title, Book.author, Passage.text)
    question = select(*columns).join(Passage.book)
    question = question.where(Passage.made_by == embedder.name)
    if db.get_bind().dialect.name == "postgresql":
        distance = Passage.meaning.cosine_distance(meaning)
        rows = db.execute(
            question.add_columns((1 - distance).label("similarity"))
            .where(distance <= 1 - embedder.near_enough)
            .order_by(distance, Passage.id)
            .limit(most)
        )
        return [Found(*row) for row in rows]
    # SQLite has no vectors. For a few books, Python can compare them one by one.
    found = [
        Found(book_id, title, author, text, similarity(meaning, numbers))
        for book_id, title, author, text, numbers in db.execute(
            question.add_columns(Passage.meaning)
        )
    ]
    found = [one for one in found if one.similarity >= embedder.near_enough]
    return sorted(found, key=lambda one: -one.similarity)[:most]
