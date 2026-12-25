"""Step 1: look into the cache first. Only if nothing is there, ask the database."""

import json

from redis import Redis
from sqlalchemy import Engine

from app.practice_database import practice_database
from app.practice_redis import PRACTICE, practice_cache
from lessons.lesson_72_redis.library import Books, ask_database, fill

KEY = PRACTICE + "best"


def best_books(redis: Redis, engine: Engine) -> Books:
    found = redis.get(KEY)
    if found is not None:
        return json.loads(found)
    answer = ask_database(engine)
    redis.set(KEY, json.dumps(answer))
    return answer


if __name__ == "__main__":
    with practice_database() as engine, practice_cache() as cache:
        fill(engine)
        redis = cache.client
        print("before:", redis.get(KEY))
        print("first: ", best_books(redis, engine))
        print("Redis: ", redis.get(KEY))
        print("second:", best_books(redis, engine))
