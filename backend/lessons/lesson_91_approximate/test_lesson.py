"""These tests check the claims of lesson 91."""

import pytest
from sqlalchemy import text

from app.practice_database import NoPostgresError
from lessons.lesson_91_approximate.library import (
    ask,
    build,
    fill,
    make_vectors,
    practice_texts,
    recall,
    true_answers,
)
from lessons.lesson_91_approximate.step2_breaks import STOP_EARLY, rare_rows
from lessons.lesson_91_approximate.step3_better import GO_ON


def test_more_effort_finds_more() -> None:
    questions = make_vectors(20, seed=7)
    try:
        with practice_texts(books=False) as engine:
            fill(engine, make_vectors(20_000))
            build(engine)
            with engine.begin() as connection:
                true, _ = true_answers(connection, questions)
                shares = []
                for effort in (10, 400):
                    connection.execute(text(f"SET LOCAL hnsw.ef_search = {effort}"))
                    shares.append(recall(ask(connection, questions)[0], true))
    except NoPostgresError as error:
        pytest.skip(str(error))
    assert shares[0] < shares[1]
    assert shares[1] > 0.9


def test_a_filter_afterwards_leaves_too_few_rows() -> None:
    try:
        assert min(rare_rows(STOP_EARLY, count=5_000)) < 10
        assert min(rare_rows(GO_ON, count=5_000)) == 10
    except NoPostgresError as error:
        pytest.skip(str(error))
