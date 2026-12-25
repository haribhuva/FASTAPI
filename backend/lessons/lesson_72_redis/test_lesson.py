"""These tests check the claims of lesson 72."""

from collections.abc import Iterator

import pytest
from redis.exceptions import RedisError
from sqlalchemy import Engine

from app.cache import Cache, connect
from app.practice_redis import PRACTICE, NoRedisError, practice_cache
from lessons.lesson_72_redis import step1_works, step3_better
from lessons.lesson_72_redis.library import ask_database, fill
from lessons.lesson_72_redis.step2_breaks import my_loans


@pytest.fixture
def cache() -> Iterator[Cache]:
    try:
        with practice_cache() as cache:
            yield cache
    except NoRedisError as error:
        pytest.skip(str(error))


@pytest.fixture
def engine(postgres: Engine) -> Engine:
    fill(postgres, reviews=5_000)
    return postgres


def test_without_an_end_the_old_answer_stays(cache: Cache, engine: Engine) -> None:
    redis = cache.client
    best = step1_works.best_books(redis, engine)[0]
    step3_better.add_bad_reviews(engine, int(best[0]))
    assert ask_database(engine)[0] != best
    assert step1_works.best_books(redis, engine)[0] == best
    assert redis.ttl(PRACTICE + "best") == -1


def test_a_key_without_the_member_shows_the_wrong_loans(cache: Cache) -> None:
    my_loans(cache.client, "ben")
    assert my_loans(cache.client, "asha") == ["Divorce for beginners"]


def test_a_change_is_seen_at_once(cache: Cache, engine: Engine) -> None:
    best = step3_better.best_books(cache, engine)[0]
    assert 0 < cache.client.ttl(cache.prefix + "best") <= 60
    step3_better.review_badly(cache, engine, int(best[0]))
    assert step3_better.best_books(cache, engine)[0] == ask_database(engine)[0] != best


def test_redis_may_be_gone(engine: Engine) -> None:
    broken = connect("redis://127.0.0.1:1/0")
    with pytest.raises(RedisError):
        step1_works.best_books(broken, engine)
    assert step3_better.best_books(Cache(broken), engine) == ask_database(engine)
