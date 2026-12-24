"""Step 3: "the next ones after this book", instead of "page 5,000"."""

import base64
import binascii
import json

from sqlalchemy import select, tuple_
from sqlalchemy.orm import Session

from app.models import LARGEST_ID
from app.practice_database import practice_database
from lessons.lesson_44_pagination.library import Book, Page, fill

LONGEST_CURSOR = 2_000


class BadCursorError(Exception):
    """The visitor sent something that we have never given out."""


def make_cursor(title: str, book_id: int) -> str:
    """Pack the place into one short text that fits into a web address."""
    return base64.urlsafe_b64encode(json.dumps([title, book_id]).encode()).decode()


def read_cursor(cursor: str) -> tuple[str, int]:
    if len(cursor) > LONGEST_CURSOR:
        raise BadCursorError
    try:
        title, book_id = json.loads(base64.urlsafe_b64decode(cursor))
        title.encode()  # some broken texts cannot be sent to the database
    except (binascii.Error, ValueError, TypeError, AttributeError) as error:
        raise BadCursorError from error
    # type(...) is int: isinstance would allow True, which is a kind of int.
    if type(book_id) is not int or not 1 <= book_id <= LARGEST_ID:
        raise BadCursorError
    if "\0" in title:  # PostgreSQL cannot store this character
        raise BadCursorError
    return title, book_id


def page_after(
    session: Session, cursor: str | None = None, size: int = 20
) -> tuple[Page, str | None]:
    """Return one page, and the cursor for the next one, or None at the end."""
    question = select(Book.id, Book.title).order_by(Book.title, Book.id)
    if cursor is not None:
        place = read_cursor(cursor)
        question = question.where(tuple_(Book.title, Book.id) > place)
    # Ask for one more than we show. So we know whether there is a next page.
    found = session.execute(question.limit(size + 1)).all()
    page = found[:size]
    if len(found) <= size:
        return page, None
    return page, make_cursor(page[-1].title, page[-1].id)


if __name__ == "__main__":
    with practice_database() as engine:
        fill(engine, books=100)
        with Session(engine) as session:
            first, cursor = page_after(session, size=3)
            print("page 1:", [book.id for book in first], cursor)
            session.add(Book(title="A new book"))
            session.commit()
            second, cursor = page_after(session, cursor, size=3)
            print("page 2:", [book.id for book in second], cursor)
