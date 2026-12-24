"""Books, and two kinds of questions: a slow one, and a small one asked very often."""

from sqlalchemy import Engine, text

SLOW = text("SELECT count(*) FROM books WHERE title LIKE :part")
SMALL = text("SELECT title FROM books WHERE id = :id")


def fill(engine: Engine, books: int = 300_000) -> None:
    with engine.begin() as connection:
        connection.execute(
            text("CREATE TABLE books (id serial PRIMARY KEY, title varchar NOT NULL)")
        )
        connection.execute(
            text(
                "INSERT INTO books (title) SELECT 'Book ' || n"
                " FROM generate_series(1, CAST(:books AS integer)) AS n"
            ),
            {"books": books},
        )


def a_normal_day(engine: Engine) -> None:
    """Three slow searches, and a page that asks for 3,000 books one by one."""
    with engine.connect() as connection:
        for part in ("%77%", "%123%", "%9999%"):
            connection.execute(SLOW, {"part": part}).all()
        for number in range(1, 3_001):
            connection.execute(SMALL, {"id": number}).all()
