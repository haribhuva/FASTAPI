"""200,000 books, sorted by title. Many titles exist several times."""

from collections.abc import Sequence

from sqlalchemy import Engine, Index, Row, text
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from lessons.lesson_41_indexes.library import do

BOOKS = 200_000
Page = Sequence[Row]


class Base(DeclarativeBase):
    pass


class Book(Base):
    __tablename__ = "books"
    __table_args__ = (Index("title_then_id", "title", "id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]


def fill(engine: Engine, books: int = BOOKS) -> None:
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.execute(
            text(
                # Four books share each title.
                "INSERT INTO books (title)"
                " SELECT 'Book ' || lpad((n / 4)::text, 6, '0')"
                " FROM generate_series(1, CAST(:books AS integer)) AS n"
            ),
            {"books": books},
        )
        session.commit()
    do(engine, "ANALYZE books")
