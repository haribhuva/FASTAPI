"""DO NOT USE IN PRODUCTION. A script for the night that destroys the backup."""

import tempfile
from pathlib import Path

from lessons.lesson_103_maintenance.library import SIZES, Helper, practice_library

# It looks harmless. But ">" empties the file before pg_dump has even begun.
CARELESS = """
pg_dump --username library --format=custom "$DATABASE" > "$FOLDER/library.dump"
echo "backup done"
"""


def two_nights(helper: Helper) -> list[tuple[str, int]]:
    """In the second night, the password is a new one. Nobody told the script."""
    nights = []
    file = helper.backups / "library.dump"
    for password in ({}, {"PGPASSWORD": "the-new-one"}):
        done = helper.run("bash", "-c", CARELESS, **password)
        nights.append((done.stdout.strip(), file.stat().st_size))
    return nights


def main() -> None:
    with tempfile.TemporaryDirectory() as folder, practice_library(SIZES) as engine:
        helper = Helper(engine, Path(folder))
        for number, (words, size) in enumerate(two_nights(helper), start=1):
            print(f"night {number}: {words}, {size / 1000:.0f} kB")


if __name__ == "__main__":
    main()
