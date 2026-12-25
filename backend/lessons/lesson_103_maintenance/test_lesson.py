"""These tests check the claims of lesson 103. They need PostgreSQL and its tools."""

import os
import stat
import time
from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy import Engine, text

from lessons.lesson_103_maintenance import step2_breaks, step3_better
from lessons.lesson_103_maintenance.library import (
    SIZES,
    Helper,
    count,
    practice_library,
    tools_are_missing,
)

pytestmark = pytest.mark.skipif(
    bool(tools_are_missing()), reason=f"not on this computer: {tools_are_missing()}"
)


@pytest.fixture(scope="module")
def engine() -> Iterator[Engine]:
    with practice_library(SIZES) as engine:
        yield engine


@pytest.fixture
def helper(engine: Engine, tmp_path: Path) -> Helper:
    return Helper(engine, tmp_path)


def test_the_careless_script_destroys_the_good_backup(helper: Helper) -> None:
    first, second = step2_breaks.two_nights(helper)
    assert first[1] > 10_000
    assert second == ("backup done", 0)


def test_ours_fails_loudly_and_keeps_the_old_one(helper: Helper) -> None:
    assert helper.back_up().returncode == 0
    code, backups = step3_better.bad_night(helper)
    assert code != 0
    assert backups == 1


def test_only_we_may_read_a_backup(helper: Helper) -> None:
    helper.back_up()
    assert stat.S_IMODE(helper.newest().stat().st_mode) == 0o600


def old_files(helper: Helper, names: list[str]) -> list[Path]:
    old = time.time() - 20 * 86_400
    files = [helper.backups / name for name in names]
    for file in files:
        file.write_text("old")
        os.utime(file, (old, old))
    return files


def test_only_our_old_files_go_and_seven_stay(helper: Helper) -> None:
    names = [f"{helper.database}-2020-01-{day:02}T00-00-00.dump" for day in range(1, 9)]
    ours = old_files(helper, names)
    foreign = old_files(helper, ["before-the-move.dump"])[0]
    helper.back_up()  # this is the ninth one
    assert [file.exists() for file in ours] == [False] * 2 + [True] * 6
    assert foreign.exists()


def test_after_an_accident_nothing_is_deleted(helper: Helper) -> None:
    names = [f"{helper.database}-2020-01-{day:02}T00-00-00.dump" for day in range(1, 9)]
    ours = old_files(helper, names)
    assert helper.back_up(KEEP_ALL="1").returncode == 0
    assert all(file.exists() for file in ours)


def test_the_monthly_test_counts_and_cleans(helper: Helper) -> None:
    helper.back_up()
    done = helper.restore(helper.newest(), DROP="1")
    assert done.returncode == 0
    assert "books: 2000" in done.stdout
    assert "reviews: 3000" in done.stdout
    assert "does not exist" in helper.ask("SELECT 1", helper.copy)


def test_half_a_backup_leaves_nothing_behind(helper: Helper) -> None:
    helper.back_up()
    half = helper.backups / "half.dump"
    half.write_bytes(helper.newest().read_bytes()[:9_000])
    assert helper.restore(half).returncode != 0
    assert "does not exist" in helper.ask("SELECT 1", helper.copy)


def test_a_restore_never_overwrites(helper: Helper, engine: Engine) -> None:
    helper.back_up()
    script = ("bash", "deploy/restore.sh", str(helper.newest()), helper.database)
    assert helper.run(*script).returncode != 0
    assert count(engine, "books") == SIZES["books"]


def test_a_strange_name_is_refused(helper: Helper) -> None:
    script = ("bash", "deploy/restore.sh", "x.dump", "library; DROP")
    assert helper.run(*script).returncode == 2


# The next two make a library of their own. It replaces the one of the others, so they
# must stay at the end.
def test_after_an_accident_everything_comes_back(tmp_path: Path) -> None:
    with practice_library(SIZES | {"books": 100}) as engine:
        helper = Helper(engine, tmp_path)
        helper.back_up()
        before = count(engine, "reviews")
        step3_better.accident(engine)
        assert count(engine, "reviews") == 0
        engine.dispose()
        assert helper.restore(helper.newest()).returncode == 0
        step3_better.swap(helper)
        assert count(engine, "reviews") == before
        step3_better.remove_broken(helper)


def test_one_table_can_come_back_alone(tmp_path: Path) -> None:
    """The command from part 4 of the guide. Rows that are still there stay."""
    with practice_library(SIZES | {"books": 100}) as engine:
        helper = Helper(engine, tmp_path)
        helper.back_up()
        before = count(engine, "reviews")
        with engine.begin() as connection:
            connection.execute(text("DELETE FROM reviews WHERE book_id > 10"))
            connection.execute(text("UPDATE reviews SET comment = 'newer'"))
        assert helper.restore(helper.newest()).returncode == 0
        options = "--data-only --inserts --on-conflict-do-nothing --table=reviews"
        command = (
            f"pg_dump -U library {options} {helper.copy} | psql -U library "
            f"-d {helper.database} --quiet --single-transaction -v ON_ERROR_STOP=1"
        )
        assert helper.run("sh", "-c", command).returncode == 0
        helper.ask(f"DROP DATABASE {helper.copy}", "postgres")
        assert count(engine, "reviews") == before
        assert count(engine, "reviews WHERE comment = 'newer'") > 0
