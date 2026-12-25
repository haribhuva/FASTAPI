"""Remember expensive answers in Redis for a while (lesson 72)."""

import logging
from collections import defaultdict
from collections.abc import Callable, Iterator
from threading import Lock
from typing import Annotated

from fastapi import Depends
from pydantic import TypeAdapter
from redis import Redis
from redis.exceptions import RedisError

from app.breaker import Breaker
from app.metrics import cache_answers
from app.settings import get_settings

logger = logging.getLogger("library.cache")

# The cache should save time. If it needs longer than this, we ask the database.
PATIENCE = 0.2


def connect(url: str) -> Redis:
    """Make a client. It opens its connections only when somebody needs one."""
    # No second try: we have the database, so nobody has to wait for the cache.
    return Redis.from_url(
        url, socket_timeout=PATIENCE, socket_connect_timeout=PATIENCE, retry=None
    )


class Cache:
    """The app must also work without it. So no method ever fails because of Redis."""

    def __init__(self, client: Redis | None, prefix: str = "library:") -> None:
        self.client = client
        self.prefix = prefix
        self.breaker = Breaker()
        # One lock for each key. The app has only a few keys, with fixed names.
        self.locks: defaultdict[str, Lock] = defaultdict(Lock)

    def try_redis[T](self, work: Callable[[Redis], T]) -> T | None:
        """Ask Redis, or return None. After several failures, do not even ask."""
        if self.client is None or not self.breaker.may_ask():
            return None
        try:
            answer = work(self.client)
        except RedisError as error:
            logger.warning("no cache: %s", type(error).__name__)
            if self.breaker.failed():
                logger.error("Redis does not answer. We go on without it")
            return None
        self.breaker.worked()
        return answer

    def get_or_make[T](
        self, key: str, seconds: int, kind: TypeAdapter[T], make: Callable[[], T]
    ) -> T:
        """Give back the remembered answer, or make it and remember it."""
        if self.client is None:
            return make()
        name = self.prefix + key
        found = self.try_redis(lambda redis: redis.get(name))
        cache_answers.labels("miss" if found is None else "hit").inc()
        if found is not None:
            return kind.validate_json(found)
        # If the answer is gone, a whole crowd may stand here. One asks (lesson 73).
        with self.locks[key]:
            found = self.try_redis(lambda redis: redis.get(name))
            if found is not None:
                return kind.validate_json(found)
            answer = make()
            self.try_redis(
                lambda redis: redis.set(name, kind.dump_json(answer), seconds)
            )
            return answer

    def get[T](self, key: str, kind: TypeAdapter[T]) -> T | None:
        """The remembered answer, or None."""
        found = self.try_redis(lambda redis: redis.get(self.prefix + key))
        return None if found is None else kind.validate_json(found)

    def put[T](self, key: str, seconds: int, kind: TypeAdapter[T], answer: T) -> None:
        """For keys that come from visitors. get_or_make would keep a lock for each."""
        value = kind.dump_json(answer)
        self.try_redis(lambda redis: redis.set(self.prefix + key, value, seconds))

    def forget(self, key: str) -> None:
        """Call this after the commit. Before it, others would save the old answer.

        If Redis does not answer, the old answer stays until its time is over.
        """
        self.try_redis(lambda redis: redis.delete(self.prefix + key))


def common_memory() -> Cache:
    """What all copies of the app must count together (lesson 82).

    It has its own breaker, and it opens no connection before the first question.
    """
    url = get_settings().redis_url
    return Cache(connect(url) if url else None)


def open_cache() -> Iterator[Cache]:
    """Open the cache when the app starts. Without an address, there is none."""
    url = get_settings().redis_url
    client = connect(url) if url else None
    yield Cache(client)
    if client is not None:
        client.close()


AppCache = Annotated[Cache, Depends(open_cache, scope="lifespan")]
