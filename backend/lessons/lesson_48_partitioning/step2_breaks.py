"""Step 2: DO NOT USE IN PRODUCTION. Three surprises of a table in parts."""

from datetime import date

from sqlalchemy import Engine
from sqlalchemy.exc import DBAPIError

from app.practice_database import practice_database
from lessons.lesson_48_partitioning.library import COLUMNS, do, parts_touched
from lessons.lesson_48_partitioning.step1_works import create


def attempt(engine: Engine, command: str) -> str:
    try:
        do(engine, command)
    except DBAPIError as error:
        return str(error.orig).splitlines()[0]
    return "it worked"


NEW_YEAR = "INSERT INTO visits VALUES (1, '2026-01-01', 7)"
ONLY_ID = (
    f"CREATE TABLE wrong ({COLUMNS}, PRIMARY KEY (id)) PARTITION BY RANGE (visited_on)"
)


if __name__ == "__main__":
    with practice_database() as engine:
        create(engine, date(2023, 1, 1), months=36)
        print("new year:", attempt(engine, NEW_YEAR))
        print("only the id:", attempt(engine, ONLY_ID))
        parts = parts_touched(engine, "SELECT * FROM visits WHERE member_id = 7")
        print("visits of one member: PostgreSQL looks into", len(parts), "parts")
