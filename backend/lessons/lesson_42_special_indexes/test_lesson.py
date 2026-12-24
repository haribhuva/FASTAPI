"""These tests check the claims of lesson 42, with fewer rows."""

import pytest
from sqlalchemy import Engine, text
from sqlalchemy.exc import IntegrityError

from lessons.lesson_41_indexes.library import do, explain, way
from lessons.lesson_42_special_indexes.library import add_loans, fill, megabytes
from lessons.lesson_42_special_indexes.step1_works import ALL_LOANS, OPEN_LOANS, OVERDUE
from lessons.lesson_42_special_indexes.step3_better import (
    COVERING,
    MY_LOANS,
    PLAIN,
    never_used,
)


@pytest.fixture
def library(postgres: Engine) -> Engine:
    fill(postgres, loans=100_000)
    return postgres


def test_a_partial_index_is_small_and_used(library: Engine) -> None:
    do(library, ALL_LOANS)
    do(library, OPEN_LOANS)
    assert megabytes(library, "open_loans") * 20 < megabytes(library, "all_loans")
    assert "on open_loans" in "\n".join(explain(library, OVERDUE))


def test_a_partial_index_needs_its_condition_in_the_question(library: Engine) -> None:
    do(library, OPEN_LOANS)
    question = OVERDUE.replace("returned_on IS NULL AND ", "")
    assert way(explain(library, question)) == "Seq Scan"


def test_a_covering_index_does_not_need_the_table(library: Engine) -> None:
    do(library, COVERING)
    assert way(explain(library, MY_LOANS)) == "Index Only Scan"
    # One more column, and the table is needed again.
    question = MY_LOANS.replace("due_on", "due_on, returned_on")
    assert "Only" not in way(explain(library, question))


def test_new_rows_must_be_looked_up_in_the_table(library: Engine) -> None:
    do(library, COVERING)
    assert "Heap Fetches: 0" in "\n".join(explain(library, MY_LOANS))
    add_loans(library, 50_000)
    assert "Heap Fetches: 0" not in "\n".join(explain(library, MY_LOANS))


def test_useless_indexes_can_be_found(library: Engine) -> None:
    do(library, PLAIN)
    do(library, "CREATE INDEX just_in_case ON loans (book_id)")
    explain(library, MY_LOANS)
    library.dispose()
    assert never_used(library) == ["just_in_case"]


def test_a_partial_unique_index_is_a_rule(postgres: Engine) -> None:
    do(postgres, "CREATE TABLE cards (id serial, member_id integer, valid boolean)")
    do(
        postgres,
        "CREATE UNIQUE INDEX one_valid_card ON cards (member_id) WHERE valid",
    )
    add = "INSERT INTO cards (member_id, valid) VALUES (1, {})"
    for valid in ("false", "false", "true"):
        do(postgres, add.format(valid))
    with pytest.raises(IntegrityError):
        do(postgres, add.format("true"))
    with postgres.connect() as connection:
        assert connection.scalar(text("SELECT count(*) FROM cards")) == 3
