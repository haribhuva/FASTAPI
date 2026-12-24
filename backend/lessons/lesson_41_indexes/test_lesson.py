"""These tests check the claims of lesson 41, with fewer rows."""

import pytest
from sqlalchemy import Engine

from lessons.lesson_41_indexes import questions
from lessons.lesson_41_indexes.library import do, explain, fill, way
from lessons.lesson_41_indexes.step3_better import MEMBER_THEN_DAY, ON_MEMBER


@pytest.fixture
def library(postgres: Engine) -> Engine:
    fill(postgres, loans=100_000, members=10_000)
    return postgres


def test_an_index_changes_the_way_and_not_the_answer(library: Engine) -> None:
    before = explain(library, questions.ONE_MEMBER)
    assert way(before) == "Seq Scan"
    assert "Rows Removed by Filter: 99990" in "\n".join(before)
    do(library, ON_MEMBER)
    after = explain(library, questions.ONE_MEMBER)
    assert "Index Scan" in way(after)
    assert "rows=10 " in before[0].split("actual")[1]
    assert "rows=10 " in after[0].split("actual")[1]


@pytest.mark.parametrize("name", ["CALCULATED", "IN_THE_MIDDLE", "NEARLY_ALL"])
def test_the_index_does_not_help_here(library: Engine, name: str) -> None:
    do(library, ON_MEMBER)
    assert "Seq Scan" in way(explain(library, getattr(questions, name)))


def test_two_columns_find_and_sort(library: Engine) -> None:
    do(library, MEMBER_THEN_DAY)
    steps = way(explain(library, questions.NEWEST))
    assert "Index Scan" in steps
    assert "Sort" not in steps


def test_the_second_column_alone_reads_nearly_everything(library: Engine) -> None:
    def pages(question: str) -> int:
        report = "\n".join(explain(library, question))
        first = report.split("Buffers: shared ")[1].split("\n")[0]
        return sum(int(part.split("=")[1]) for part in first.split())

    do(library, MEMBER_THEN_DAY)
    assert pages(questions.ONE_DAY) > 20 * pages(questions.ONE_MEMBER)
