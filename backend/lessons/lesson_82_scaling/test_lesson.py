"""These tests check the claims of lesson 82."""

import pytest

from app.practice_redis import NoRedisError, practice_cache
from lessons.lesson_82_scaling.library import Copies, try_it
from lessons.lesson_82_scaling.step3_better import survives_a_restart


def test_one_copy_may_remember_everything_itself() -> None:
    with Copies([8865]) as copies:
        assert try_it(copies) == ([200] * 6, 5)


def test_two_copies_do_not_know_what_the_other_one_knows() -> None:
    with Copies([8866, 8867]) as copies:
        visits, allowed = try_it(copies)
    assert sorted(visits) == [200] * 3 + [401] * 3
    assert allowed == 10


def test_with_a_common_memory_all_copies_are_the_same() -> None:
    try:
        with practice_cache() as cache, Copies([8868, 8869], cache.prefix) as copies:
            assert try_it(copies) == ([200] * 6, 5)
            assert survives_a_restart(copies) == 200
    except NoRedisError as error:
        pytest.skip(str(error))
