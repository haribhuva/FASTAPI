"""Tests for the log of slow questions."""

import pytest
from sqlalchemy import Engine, bindparam, select, text
from sqlalchemy.exc import DBAPIError

from app.database import make_engine
from app.slow_questions import report_slow


def test_a_slow_question_is_logged_without_its_values(
    engine: Engine, caplog: pytest.LogCaptureFixture
) -> None:
    report_slow(engine, limit=0)
    with engine.connect() as connection:
        connection.execute(select(bindparam("email", "ana@example.com")))
    assert "SELECT" in caplog.text
    assert "ana@example.com" not in caplog.text


def test_a_quick_question_is_not_logged(
    engine: Engine, caplog: pytest.LogCaptureFixture
) -> None:
    report_slow(engine, limit=60)
    with engine.connect() as connection:
        connection.execute(select(1))
    assert caplog.text == ""


def test_a_failed_question_is_logged_too(
    engine: Engine, caplog: pytest.LogCaptureFixture
) -> None:
    report_slow(engine, limit=0)
    with pytest.raises(DBAPIError), engine.connect() as connection:
        connection.execute(text("SELECT nothing FROM nowhere"))
    assert "nowhere" in caplog.text


def test_errors_do_not_show_the_values() -> None:
    engine = make_engine("sqlite://")
    question = text("SELECT nothing FROM nowhere WHERE email = :email")
    with pytest.raises(DBAPIError) as caught, engine.connect() as connection:
        connection.execute(question, {"email": "ana@example.com"})
    assert "ana@example.com" not in str(caught.value)
