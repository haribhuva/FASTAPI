"""Our backup, a night that goes wrong, an accident, and the repair."""

import tempfile
from pathlib import Path

from sqlalchemy import Engine, text

from lessons.lesson_103_maintenance.library import (
    SIZES,
    Helper,
    count,
    practice_library,
)


def bad_night(helper: Helper) -> tuple[int, int]:
    """The password is wrong. Return the exit code, and how many backups we have."""
    code = helper.back_up(PGPASSWORD="the-new-one").returncode
    return code, len(list(helper.backups.iterdir()))


def accident(engine: Engine) -> None:
    """Somebody wanted to delete ONE review, and forgot the WHERE."""
    with engine.begin() as connection:
        connection.execute(text("DELETE FROM reviews"))


def swap(helper: Helper) -> None:
    """The app is stopped. Now the good copy gets the name of the broken one."""
    for old, new in (
        (helper.database, f"{helper.database}_broken"),
        (helper.copy, helper.database),
    ):
        helper.ask(f"ALTER DATABASE {old} RENAME TO {new}", "postgres")


def remove_broken(helper: Helper) -> None:
    helper.ask(f"DROP DATABASE IF EXISTS {helper.database}_broken", "postgres")


def main() -> None:
    with tempfile.TemporaryDirectory() as folder, practice_library(SIZES) as engine:
        helper = Helper(engine, Path(folder))
        helper.back_up()
        code, backups = bad_night(helper)
        print(f"a bad night: exit code {code}, and we still have {backups} good backup")
        accident(engine)
        print("reviews after the accident:", count(engine, "reviews"))
        engine.dispose()  # nobody may be inside while we swap
        print(helper.restore(helper.newest()).stdout.strip())
        swap(helper)
        print("reviews after the repair:", count(engine, "reviews"))
        remove_broken(helper)


if __name__ == "__main__":
    main()
