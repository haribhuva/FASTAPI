"""These tests check the claims of lesson 48."""

from datetime import date

import pytest
from sqlalchemy import Engine, text

from lessons.lesson_48_partitioning.library import do, fill, parts_touched
from lessons.lesson_48_partitioning.step1_works import ONE_MONTH, create, next_month
from lessons.lesson_48_partitioning.step2_breaks import NEW_YEAR, ONLY_ID, attempt
from lessons.lesson_48_partitioning.step3_better import forget_before, prepare


@pytest.fixture
def visits(postgres: Engine) -> Engine:
    create(postgres, date(2023, 1, 1), months=36)
    return postgres


def test_a_question_about_one_month_reads_one_part(visits: Engine) -> None:
    fill(visits, "visits", 3_600)
    assert parts_touched(visits, ONE_MONTH) == ["visits_2024_05"]
    assert len(parts_touched(visits, "SELECT * FROM visits WHERE member_id = 7")) == 36


def test_a_function_around_the_date_reads_all_parts(visits: Engine) -> None:
    question = "SELECT * FROM visits WHERE to_char(visited_on, 'YYYY-MM') = '2024-05'"
    assert len(parts_touched(visits, question)) == 36


def test_a_missing_part_and_a_missing_key(visits: Engine) -> None:
    assert "no partition" in attempt(visits, NEW_YEAR)
    assert "must include all partitioning columns" in attempt(visits, ONLY_ID)


def test_the_same_id_is_possible_in_two_months(visits: Engine) -> None:
    do(visits, "INSERT INTO visits VALUES (1, '2024-05-01', 7), (1, '2024-06-01', 7)")


def test_parts_are_made_early_and_removed_late(visits: Engine) -> None:
    prepare(visits, date(2025, 12, 28))
    prepare(visits, date(2025, 12, 28))
    assert attempt(visits, NEW_YEAR) == "it worked"
    do(visits, "INSERT INTO visits VALUES (2, '2023-01-31', 7), (3, '2023-02-01', 7)")
    assert forget_before(visits, date(2023, 2, 1)) == ["visits_2023_01"]
    with visits.connect() as connection:
        ids = connection.scalars(text("SELECT id FROM visits ORDER BY id")).all()
    assert ids == [1, 3]


def test_the_year_changes_after_december() -> None:
    assert next_month(date(2025, 12, 1)) == date(2026, 1, 1)
    assert next_month(date(2025, 1, 1)) == date(2025, 2, 1)
