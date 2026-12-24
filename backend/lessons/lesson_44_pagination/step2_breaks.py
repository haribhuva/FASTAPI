"""Step 2: DO NOT USE IN PRODUCTION. Deep pages, and a book that arrives meanwhile."""

from sqlalchemy.orm import Session

from app.practice_database import practice_database
from lessons.lesson_41_indexes.library import explain
from lessons.lesson_44_pagination.library import Book, fill
from lessons.lesson_44_pagination.step1_works import page_by_number


def read_two_pages(session: Session) -> tuple[list[int], list[int]]:
    """Between page 1 and page 2, a colleague adds a book at the beginning."""
    first = [book.id for book in page_by_number(session, 1, size=3)]
    session.add(Book(title="A new book"))
    session.commit()
    second = [book.id for book in page_by_number(session, 2, size=3)]
    return first, second


DEEP = "SELECT id, title FROM books ORDER BY title, id LIMIT 20 OFFSET {}"

if __name__ == "__main__":
    with practice_database() as engine:
        fill(engine)
        for offset in (0, 100_000):
            report = explain(engine, DEEP.format(offset))
            print(f"OFFSET {offset}:")
            print("  ", report[2].strip()[:26], report[2].split("(actual")[1][:-1])
            print("  ", report[-1])
        with Session(engine) as session:
            print("page 1 and page 2:", *read_two_pages(session))
