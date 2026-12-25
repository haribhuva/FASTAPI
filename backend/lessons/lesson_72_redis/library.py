"""Half a million reviews, and a question that has to read them all."""

from sqlalchemy import Engine, text

REVIEWS = 500_000
BEST = text(
    "SELECT book_id, CAST(round(avg(stars), 2) AS float) AS stars FROM reviews"
    " GROUP BY book_id ORDER BY avg(stars) DESC, book_id LIMIT 3"
)
Books = list[list[float]]


def fill(engine: Engine, reviews: int = REVIEWS) -> None:
    """1,000 books. The database invents the reviews itself."""
    with engine.begin() as connection:
        connection.execute(
            text("CREATE TABLE reviews (book_id integer, stars integer)")
        )
        connection.execute(
            text(
                "INSERT INTO reviews SELECT n % 1000 + 1, 1 + n * 7919 % 1000 % 5"
                " FROM generate_series(1, CAST(:reviews AS bigint)) AS n"
            ),
            {"reviews": reviews},
        )


def ask_database(engine: Engine) -> Books:
    """The three best books, with their stars."""
    with engine.connect() as connection:
        return [[row.book_id, row.stars] for row in connection.execute(BEST)]


def add_bad_reviews(engine: Engine, book_id: int, number: int = 300) -> None:
    """Many readers did not like this book."""
    command = text(
        "INSERT INTO reviews SELECT :book, 1"
        " FROM generate_series(1, CAST(:number AS bigint))"
    )
    with engine.begin() as connection:
        connection.execute(command, {"book": book_id, "number": number})
