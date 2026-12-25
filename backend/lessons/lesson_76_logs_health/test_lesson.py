"""These tests check the claims of lesson 76."""

import json

from lessons.lesson_76_logs_health import step1_works, step3_better
from lessons.lesson_76_logs_health.library import VISITS, Copy, Database, Guard
from lessons.lesson_76_logs_health.step2_breaks import health_with_database


def test_a_search_in_text_finds_too_much() -> None:
    found = [v for v in VISITS if "500" in step1_works.line(v)]
    assert len(found) == 4
    assert len([v for v in VISITS if v[3] == 500]) == 2


def test_a_search_in_a_field_is_exact() -> None:
    lines = [json.loads(step3_better.line(visit)) for visit in VISITS]
    assert [v["request_id"] for v in lines if v["status"] == 500] == ["a3", "a5"]


def test_a_sick_database_must_not_restart_the_app() -> None:
    database = Database()
    database.well = False
    careless = [Copy(database)]
    Guard(careless, health_with_database, health_with_database).look()
    assert careless[0].starts == 2

    careful = [Copy(database)]
    guard = Guard(careful, step3_better.live, step3_better.ready)
    assert guard.look() == 0
    database.well = True
    assert guard.look() == 1
    assert careful[0].starts == 1
