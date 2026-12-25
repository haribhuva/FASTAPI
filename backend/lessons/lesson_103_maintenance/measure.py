"""How long do a backup and its test take, with a full library? About a minute."""

import tempfile
import time
from pathlib import Path

from lessons.lesson_100_load_test.library import LARGE
from lessons.lesson_103_maintenance.library import Helper, practice_library


def main() -> None:
    middle = {name: number // 10 for name, number in LARGE.items()}
    for sizes in (middle, LARGE):
        with tempfile.TemporaryDirectory() as folder, practice_library(sizes) as engine:
            helper = Helper(engine, Path(folder))
            question = f"SELECT pg_database_size('{helper.database}')"
            megabytes = int(helper.ask(question)) / 1e6
            start = time.perf_counter()
            helper.back_up()
            written = time.perf_counter()
            helper.restore(helper.newest(), DROP="1")
            restored = time.perf_counter()
            size = helper.newest().stat().st_size / 1e6
        print(f"{sizes['books']} books, {megabytes:.0f} MB in the database")
        print(f"  backup: {written - start:.1f} s, {size:.1f} MB")
        print(f"  restore and count: {restored - written:.1f} s")


if __name__ == "__main__":
    main()
