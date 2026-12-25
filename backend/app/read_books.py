"""Make the passages of all books new. Run: uv run python -m app.read_books

You need it once for the books from before lesson 90, and whenever you choose another
embedder. New and changed books get a job, and the worker does it.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import make_engine
from app.models import Book
from app.passages import read_book
from app.settings import get_settings


def read_all(db: Session) -> int:
    numbers = list(db.scalars(select(Book.id).order_by(Book.id)))
    for number in numbers:
        read_book(db, {"book_id": number})
        db.commit()  # each book for itself, so that a stop loses little
    return len(numbers)


if __name__ == "__main__":
    engine = make_engine(get_settings().database_address())
    with Session(engine) as session:
        print("books read:", read_all(session))
    engine.dispose()
