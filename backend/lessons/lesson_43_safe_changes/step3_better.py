"""Step 3: the same changes, in small steps that nobody notices."""

import time

from sqlalchemy import Engine, text
from sqlalchemy.exc import OperationalError

from app.practice_database import practice_database
from lessons.lesson_43_safe_changes.library import (
    fill,
    outside_a_transaction,
    visitors,
)

INDEX = "CREATE INDEX CONCURRENTLY on_title ON books (title)"


def change_politely(engine: Engine, change: str, attempts: int = 20) -> int:
    """Wait only a moment for the lock. If it is not free, step back, and try again."""
    for attempt in range(1, attempts + 1):
        try:
            with engine.begin() as connection:
                connection.execute(text("SET LOCAL lock_timeout = '100ms'"))
                connection.execute(text(change))
                return attempt
        except OperationalError as error:
            if "lock timeout" not in str(error.orig) or attempt == attempts:
                raise
        time.sleep(0.2)
    raise AssertionError("not reached")


def fill_in_batches(engine: Engine, size: int = 5_000) -> int:
    """Give each book a card number, 5,000 books at a time."""
    batches, last = 0, 0
    batch = text(
        "UPDATE books SET card = gen_random_uuid()::text"
        " WHERE id > :last AND id <= :until AND card IS NULL"
    )
    with engine.connect() as connection:
        highest = connection.scalar(text("SELECT max(id) FROM books"))
        while last < highest:
            connection.execute(batch, {"last": last, "until": last + size})
            connection.commit()  # The locks end here, and others get their turn.
            batches, last = batches + 1, last + size
    return batches


def add_card_numbers(engine: Engine) -> None:
    change_politely(engine, "ALTER TABLE books ADD COLUMN card text")
    # New books get a number from now on. Only the old ones are missing.
    change_politely(
        engine,
        "ALTER TABLE books ALTER COLUMN card SET DEFAULT gen_random_uuid()::text",
    )
    fill_in_batches(engine)
    # NOT VALID: the rule counts for new rows, and nobody checks the old ones yet.
    change_politely(
        engine,
        "ALTER TABLE books ADD CONSTRAINT card_is_there"
        " CHECK (card IS NOT NULL) NOT VALID",
    )
    # This reads the whole table, but others may go on reading and writing.
    outside_a_transaction(engine, "ALTER TABLE books VALIDATE CONSTRAINT card_is_there")
    # PostgreSQL sees the valid rule, and does not read the table again.
    change_politely(engine, "ALTER TABLE books ALTER COLUMN card SET NOT NULL")
    change_politely(engine, "ALTER TABLE books DROP CONSTRAINT card_is_there")


if __name__ == "__main__":
    with practice_database() as engine:
        fill(engine)
        for name in ("index", "cards"):
            with visitors(engine) as both:
                start = time.perf_counter()
                if name == "index":
                    outside_a_transaction(engine, INDEX)
                else:
                    add_card_numbers(engine)
                print(f"{name}: {time.perf_counter() - start:.1f} s in all")
            for kind, visitor in both.items():
                print(f"   longest wait to {kind:6}{visitor.longest:6.2f} s")
