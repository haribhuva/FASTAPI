"""Step 3: every answer has an end, a change deletes it, and Redis may be gone."""

from pydantic import TypeAdapter
from sqlalchemy import Engine

from app.cache import Cache, connect
from app.practice_database import practice_database
from app.practice_redis import practice_cache
from lessons.lesson_72_redis.library import (
    Books,
    add_bad_reviews,
    ask_database,
    fill,
)

KIND = TypeAdapter(Books)


def best_books(cache: Cache, engine: Engine) -> Books:
    return cache.get_or_make("best", 60, KIND, lambda: ask_database(engine))


def review_badly(cache: Cache, engine: Engine, book_id: int) -> None:
    add_bad_reviews(engine, book_id)  # commits at its end
    cache.forget("best")  # and only then we forget


if __name__ == "__main__":
    with practice_database() as engine, practice_cache() as cache:
        fill(engine)
        best = best_books(cache, engine)[0]
        print("the best book:     ", best)
        print("seconds to live:   ", cache.client.ttl(cache.prefix + "best"))
        review_badly(cache, engine, int(best[0]))
        print("after bad reviews: ", best_books(cache, engine)[0])
        broken = Cache(connect("redis://127.0.0.1:1/0"))
        print("without Redis:     ", best_books(broken, engine)[0])
