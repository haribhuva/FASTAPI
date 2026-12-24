"""These tests check the claims of lesson 46."""

import time

import pytest
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import DBAPIError

from lessons.lesson_46_pool.library import all_at_once
from lessons.lesson_46_pool.step1_works import short_visit
from lessons.lesson_46_pool.step2_breaks import hold_and_wait, too_many_for_the_server
from lessons.lesson_46_pool.step3_better import (
    LIMITS,
    endless_question,
    server_restarts,
    wait_without_connection,
)

SMALL = {"pool_size": 3, "max_overflow": 0, "pool_timeout": 1}


@pytest.fixture
def small(postgres: Engine):  # noqa: ANN201
    """An engine with only three connections."""
    engine = create_engine(postgres.url, **SMALL)
    yield engine
    engine.dispose()


@pytest.mark.parametrize("visit", [short_visit, wait_without_connection])
def test_three_connections_are_enough_for_thirty(small: Engine, visit) -> None:  # noqa: ANN001
    answers, _ = all_at_once(small, visit, visitors=30)
    assert answers == {"ok": 30}


def test_holding_a_connection_starves_the_others(small: Engine) -> None:
    answers, _ = all_at_once(small, hold_and_wait, visitors=30)
    assert answers["TimeoutError"] > 0
    assert answers["ok"] + answers["TimeoutError"] == 30


def test_the_server_has_a_limit_too(postgres: Engine) -> None:
    assert "too many clients" in too_many_for_the_server(postgres)


def test_an_endless_question_is_stopped(postgres: Engine) -> None:
    engine = create_engine(postgres.url, connect_args={"options": LIMITS})
    assert "statement timeout" in endless_question(engine)
    engine.dispose()


def test_a_forgotten_transaction_is_ended(postgres: Engine) -> None:
    engine = create_engine(postgres.url, connect_args={"options": LIMITS})
    with pytest.raises(DBAPIError), engine.connect() as connection:
        connection.execute(text("SELECT 1"))
        time.sleep(0.8)
        connection.execute(text("SELECT 1"))
    engine.dispose()


@pytest.mark.parametrize(
    ("ping", "expected"), [(True, "nobody noticed"), (False, "OperationalError")]
)
def test_a_ping_finds_dead_connections(
    postgres: Engine, ping: bool, expected: str
) -> None:
    engine = create_engine(postgres.url, pool_pre_ping=ping, **SMALL)
    assert server_restarts(engine) == expected
    engine.dispose()
