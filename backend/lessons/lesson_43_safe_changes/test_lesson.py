"""These tests check the claims of lesson 43, with fewer rows."""

import threading
import time

import pytest
from sqlalchemy import Engine, inspect, text
from sqlalchemy.exc import IntegrityError, OperationalError, SQLAlchemyError

from lessons.lesson_41_indexes.library import do
from lessons.lesson_43_safe_changes.library import (
    READ,
    fill,
    outside_a_transaction,
)
from lessons.lesson_43_safe_changes.step1_works import QUICK
from lessons.lesson_43_safe_changes.step2_breaks import (
    REWRITE,
    SMALL_CHANGE,
    change_during_a_report,
)
from lessons.lesson_43_safe_changes.step3_better import (
    INDEX,
    add_card_numbers,
    change_politely,
    fill_in_batches,
)


@pytest.fixture
def library(postgres: Engine) -> Engine:
    fill(postgres, books=20_000)
    return postgres


def file_of_the_table(engine: Engine) -> int:
    """A table that is written again gets a new file."""
    with engine.connect() as connection:
        return connection.scalar(text("SELECT pg_relation_filenode('books')"))


def test_only_a_changing_default_writes_the_table_again(library: Engine) -> None:
    before = file_of_the_table(library)
    do(library, QUICK)
    assert file_of_the_table(library) == before
    do(library, REWRITE)
    assert file_of_the_table(library) != before


def test_readers_queue_behind_a_waiting_change(library: Engine) -> None:
    assert change_during_a_report(library, SMALL_CHANGE, report=0.5) > 0.4


def test_a_polite_change_steps_back_and_tries_again(library: Engine) -> None:
    with library.connect() as slow_reader:
        slow_reader.execute(text(READ))
        timer = threading.Timer(0.5, slow_reader.commit)
        timer.start()
        time.sleep(0.05)
        assert change_politely(library, SMALL_CHANGE) > 1
        timer.join()
    with library.connect() as slow_reader:
        slow_reader.execute(text(READ))
        with pytest.raises(OperationalError, match="lock timeout"):
            change_politely(library, "ALTER TABLE books ADD COLUMN x text", attempts=2)


def test_the_cards_arrive_in_small_steps(library: Engine) -> None:
    add_card_numbers(library)
    card = inspect(library).get_columns("books")[-1]
    assert (card["name"], card["nullable"]) == ("card", False)
    assert inspect(library).get_check_constraints("books") == []
    with library.connect() as connection:
        different = connection.scalar(text("SELECT count(DISTINCT card) FROM books"))
    assert different == 20_000
    assert fill_in_batches(library) == 4


def test_not_valid_counts_for_new_rows_only(library: Engine) -> None:
    do(library, "UPDATE books SET copies = -1 WHERE id = 1")
    rule = "ALTER TABLE books ADD CONSTRAINT not_negative CHECK (copies >= 0)"
    with pytest.raises(IntegrityError):
        do(library, rule)
    do(library, rule + " NOT VALID")
    with pytest.raises(IntegrityError):
        do(library, "INSERT INTO books (copies) VALUES (-1)")
    with pytest.raises(IntegrityError):
        do(library, "ALTER TABLE books VALIDATE CONSTRAINT not_negative")


def test_concurrently_needs_to_be_outside_and_can_leave_ruins(library: Engine) -> None:
    with pytest.raises(SQLAlchemyError, match="cannot run inside a transaction"):
        do(library, INDEX)
    do(library, "UPDATE books SET title = 'Emma' WHERE id < 3")
    unique = INDEX.replace("CREATE INDEX", "CREATE UNIQUE INDEX")
    with pytest.raises(IntegrityError):
        outside_a_transaction(library, unique)
    with library.connect() as connection:
        ruins = "SELECT count(*) FROM pg_index WHERE NOT indisvalid"
        assert connection.scalar(text(ruins)) == 1
