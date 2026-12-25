"""The same crowd, with a real database and a real question.

Run: uv run python -m lessons.lesson_73_stampede.measure
"""

from pydantic import TypeAdapter

from app.cache import Cache
from app.practice_database import practice_database
from app.practice_redis import practice_cache
from lessons.lesson_72_redis.library import Books, ask_database, fill
from lessons.lesson_73_stampede.library import crowd

KIND = TypeAdapter(Books)


class CarelessCache(Cache):
    """The cache as it was in lesson 72: everybody who finds nothing asks."""

    def get_or_make(self, key, seconds, kind, make):  # noqa: ANN001, ANN201
        found = self.client.get(self.prefix + key)
        if found is not None:
            return kind.validate_json(found)
        answer = make()
        self.client.set(self.prefix + key, kind.dump_json(answer), ex=seconds)
        return answer


if __name__ == "__main__":
    with practice_database(pool_size=10, max_overflow=0) as engine:
        fill(engine)
        with practice_cache() as good:
            for name, cache in (
                ("without a lock", CarelessCache(good.client, good.prefix)),
                ("with a lock", good),
            ):
                asked = []

                def make(asked: list = asked) -> Books:
                    asked.append(1)
                    return ask_database(engine)

                cache.forget("best")
                waited = crowd(
                    lambda cache=cache, make=make: cache.get_or_make(
                        "best", 60, KIND, make
                    )
                )
                print(f"{name:15} questions {len(asked):3}  longest {waited:.2f} s")
