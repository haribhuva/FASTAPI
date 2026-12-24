"""Step 1: pages with OFFSET. Skip some, and show the next ones."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.practice_database import practice_database
from lessons.lesson_44_pagination.library import Book, Page, fill


def page_by_number(session: Session, number: int, size: int = 20) -> Page:
    question = (
        select(Book.id, Book.title)
        .order_by(Book.title, Book.id)
        .offset((number - 1) * size)
        .limit(size)
    )
    return session.execute(question).all()


if __name__ == "__main__":
    with practice_database() as engine:
        fill(engine, books=100)
        with Session(engine) as session:
            for number in (1, 2):
                print(f"page {number}:", page_by_number(session, number, size=3))
