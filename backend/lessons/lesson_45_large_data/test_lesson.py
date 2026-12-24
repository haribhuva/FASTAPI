"""These tests check the claims of lesson 45."""

import pytest
from sqlalchemy import Engine, event, func, select
from sqlalchemy.orm import Session

from lessons.lesson_45_large_data.library import Base, Visit, megabytes_needed
from lessons.lesson_45_large_data.measure import JOBS, objects
from lessons.lesson_45_large_data.step3_better import copy_in, insert_in_batches


@pytest.mark.parametrize("way", [objects, insert_in_batches, copy_in])
def test_all_ways_bring_the_same_rows(postgres: Engine, way) -> None:  # noqa: ANN001
    way(postgres, 6_001)
    with Session(postgres) as session:
        assert session.scalar(select(func.count()).select_from(Visit)) == 6_001
        last = session.scalars(select(Visit).order_by(Visit.id.desc())).first()
        assert (last.member_id, last.room) == (1_000, "Room 0")


def test_all_ways_count_the_same_with_different_memory(postgres: Engine) -> None:
    copy_in(postgres, 60_000)
    answers = [megabytes_needed(job, postgres) for job in JOBS]
    assert [found for found, _ in answers] == [2_000, 2_000, 2_000]
    everything, batches, database = (memory for _, memory in answers)
    if everything > 0:  # 0: this test process has been larger than the new one
        assert everything > 5 * max(batches, database, 1)


def test_batches_use_one_question_and_forget_old_objects(postgres: Engine) -> None:
    copy_in(postgres, 5_000)
    commands = []
    event.listen(
        postgres,
        "before_cursor_execute",
        lambda connection, cursor, command, *rest: commands.append(command),
    )
    question = select(Visit).execution_options(yield_per=1_000)
    with Session(postgres) as session:
        most = 0
        for _ in session.scalars(question):
            most = max(most, len(session.identity_map))
    assert len(commands) == 1
    assert most <= 2_000


def test_a_broken_copy_leaves_nothing(postgres: Engine) -> None:
    Base.metadata.create_all(postgres)

    def broken(how_many: int):  # noqa: ANN202
        yield {"member_id": 1, "room": "Room 1"}
        raise RuntimeError("the file is damaged")

    with pytest.MonkeyPatch.context() as patch, pytest.raises(RuntimeError):
        patch.setattr("lessons.lesson_45_large_data.step3_better.new_visits", broken)
        copy_in(postgres, 2)
    with Session(postgres) as session:
        assert session.scalar(select(func.count()).select_from(Visit)) == 0
