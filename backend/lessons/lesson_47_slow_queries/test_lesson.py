"""These tests check the claims of lesson 47."""

import logging

import pytest
from sqlalchemy import Engine, text
from sqlalchemy.exc import DBAPIError

from app.practice_database import NoPostgresError
from lessons.lesson_47_slow_queries.library import a_normal_day, fill
from lessons.lesson_47_slow_queries.step1_works import report_slow
from lessons.lesson_47_slow_queries.step2_breaks import what_the_server_writes
from lessons.lesson_47_slow_queries.step3_better import most_expensive, start_counting
from lessons.lesson_47_slow_queries.step4_replica import (
    ADD,
    Library,
    catch_up,
    two_databases,
)


def test_only_slow_questions_are_reported(
    postgres: Engine, caplog: pytest.LogCaptureFixture
) -> None:
    report_slow(postgres, limit=0.05)
    with postgres.connect() as connection:
        connection.execute(text("SELECT 1"))
        connection.execute(text("SELECT pg_sleep(0.1)"))
    assert [r.levelno for r in caplog.records] == [logging.WARNING]
    assert "pg_sleep" in caplog.text


def test_the_log_of_the_server_shows_private_values(postgres: Engine) -> None:
    assert "ana@example.com" in " ".join(what_the_server_writes(postgres))


def test_the_server_adds_up_each_kind_without_values(postgres: Engine) -> None:
    if not start_counting(postgres):
        pytest.skip("the server was started without pg_stat_statements")
    fill(postgres, books=5_000)
    a_normal_day(postgres)
    counted = {row.query: row.calls for row in most_expensive(postgres)}
    assert counted["SELECT title FROM books WHERE id = $1"] == 3_000
    assert counted["SELECT count(*) FROM books WHERE title LIKE $1"] == 3


def test_a_copy_is_late_but_not_for_the_writer() -> None:
    try:
        with two_databases() as (main, copy):
            library = Library(main, copy, delay=60)
            library.add_book(1, "Dune")
            assert (library.count_books(1), library.count_books(2)) == (1, 0)
            catch_up(main)
            assert library.count_books(2) == 1
            with pytest.raises(DBAPIError, match="read-only"), copy.begin() as c:
                c.execute(ADD, {"title": "Emma"})
    except NoPostgresError as error:
        pytest.skip(str(error))
