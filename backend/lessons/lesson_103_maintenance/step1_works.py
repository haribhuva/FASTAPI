"""One backup by hand, while the library is open."""

import tempfile
from pathlib import Path

from lessons.lesson_103_maintenance.library import SIZES, Helper, practice_library


def main() -> None:
    with tempfile.TemporaryDirectory() as folder, practice_library(SIZES) as engine:
        helper = Helper(engine, Path(folder))
        file = Path(folder) / "library.dump"
        options = ("--username", "library", "--format=custom", "--file", str(file))
        helper.run("pg_dump", *options, helper.database)
        print(f"we have a backup of {file.stat().st_size / 1000:.0f} kB")


if __name__ == "__main__":
    main()
