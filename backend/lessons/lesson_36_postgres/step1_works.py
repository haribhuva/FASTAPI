"""Step 1: the same Session, with a real database server."""

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.practice_database import practice_database
from lessons.lesson_36_postgres.library import Book, fill

if __name__ == "__main__":
    with practice_database() as engine:
        fill(engine)
        print("driver:", engine.dialect.name, "+", engine.dialect.driver)
        with Session(engine) as session:
            version = session.scalars(text("SHOW server_version")).one()
            print("version:", version.split()[0])
            titles = session.scalars(select(Book.title).order_by(Book.id))
            print("titles:", titles.all())
