"""Step 2: DO NOT USE IN PRODUCTION. An old answer, a wrong reader, and no Redis."""

import json

from redis import Redis
from redis.exceptions import RedisError

from app.cache import connect
from app.practice_database import practice_database
from app.practice_redis import PRACTICE, practice_cache
from lessons.lesson_72_redis.library import add_bad_reviews, ask_database, fill
from lessons.lesson_72_redis.step1_works import best_books

LOANS = {"asha": ["Dune"], "ben": ["Divorce for beginners"]}


def my_loans(redis: Redis, member: str) -> list[str]:
    """The mistake: the key does not say whose loans these are."""
    key = PRACTICE + "my_loans"
    found = redis.get(key)
    if found is not None:
        return json.loads(found)
    redis.set(key, json.dumps(LOANS[member]))
    return LOANS[member]


if __name__ == "__main__":
    with practice_database() as engine, practice_cache() as cache:
        fill(engine)
        redis = cache.client
        best = best_books(redis, engine)[0][0]
        add_bad_reviews(engine, best)
        print("the best book in the database:", ask_database(engine)[0])
        print("the best book in the cache:   ", best_books(redis, engine)[0])
        print("seconds until it is forgotten:", redis.ttl(PRACTICE + "best"))

        print("Ben asks: ", my_loans(redis, "ben"))
        print("Asha asks:", my_loans(redis, "asha"))

        try:
            best_books(connect("redis://127.0.0.1:1/0"), engine)
        except RedisError as error:
            print("Redis is gone:", type(error).__name__)
