"""These tests check the claims of lesson 27."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy import Engine, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.exc import TimeoutError as PoolTimeoutError

from lessons.lesson_27_engine import step2_breaks
from lessons.lesson_27_engine.library import copies, fill, make_engine, number_of_loans
from lessons.lesson_27_engine.step3_better import NoCopyLeftError, lend, title


@pytest.fixture
def engine(tmp_path: Path) -> Iterator[Engine]:
    engine = make_engine(tmp_path / "library.db", pool_timeout=0.1)
    fill(engine)
    yield engine
    engine.dispose()


def state(engine: Engine) -> tuple[int, int]:
    with engine.connect() as connection:
        return copies(connection, 1), number_of_loans(connection)


def test_connect_takes_changes_back(engine: Engine) -> None:
    with engine.connect() as connection:
        connection.execute(text("UPDATE books SET copies = 9"))
        assert copies(connection, 1) == 9
    assert state(engine) == (1, 0)


def test_begin_keeps_changes(engine: Engine) -> None:
    with engine.begin() as connection:
        connection.execute(text("UPDATE books SET copies = 9"))
    assert state(engine) == (9, 0)


def test_two_commits_can_leave_half_a_loan(engine: Engine) -> None:
    with pytest.raises(RuntimeError):
        step2_breaks.lend_badly(engine, 1, "Ravi")
    assert state(engine) == (0, 0)


def test_one_transaction_is_all_or_nothing(engine: Engine) -> None:
    with pytest.raises(RuntimeError):
        lend(engine, 1, "Ravi")
    assert state(engine) == (1, 0)
    lend(engine, 1, "Asha")
    assert state(engine) == (0, 1)
    with pytest.raises(NoCopyLeftError):
        lend(engine, 1, "Mina")
    assert state(engine) == (0, 1)


def test_the_pool_lends_fifteen_connections(engine: Engine) -> None:
    kept = []
    for _ in range(15):
        step2_breaks.title_badly(engine, 1, kept)
    with pytest.raises(PoolTimeoutError, match="size 5 overflow 10"):
        engine.connect()
    for connection in kept:
        connection.close()
    assert title(engine, 1) == "Dune"


def test_with_uses_one_connection_again(engine: Engine) -> None:
    for _ in range(100):
        title(engine, 1)
    assert engine.pool.checkedin() == 1
    assert engine.pool.checkedout() == 0


def test_the_default_waiting_time_is_thirty_seconds(tmp_path: Path) -> None:
    engine = make_engine(tmp_path / "other.db")
    assert engine.pool.timeout() == 30


def test_references_are_checked_in_every_connection(engine: Engine) -> None:
    with engine.connect(), engine.connect() as second:
        with pytest.raises(IntegrityError):
            lending = text("INSERT INTO loans (book_id, member) VALUES (99, 'Asha')")
            second.execute(lending)
