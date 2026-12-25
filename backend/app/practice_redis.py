"""A corner of Redis for lessons and tests. It never touches the keys of the app."""

import os
from collections.abc import Iterator
from contextlib import contextmanager

from redis.exceptions import RedisError

from app.cache import Cache, connect
from app.settings import get_settings

# The number of this process, so that two programs never share their keys.
PRACTICE = f"practice:{os.getpid()}:"


class NoRedisError(Exception):
    """Redis is needed, but it does not answer."""


@contextmanager
def practice_cache() -> Iterator[Cache]:
    """Lend a cache whose keys all begin with PRACTICE, and delete them at the end."""
    url = get_settings().redis_url
    if not url:
        raise NoRedisError("LIBRARY_REDIS_URL is not set. See lesson 72.")
    client = connect(url)
    try:
        client.ping()
    except RedisError as error:
        client.close()
        raise NoRedisError(f"Redis does not answer: {error}") from error
    try:
        yield Cache(client, prefix=PRACTICE)
    finally:
        for key in client.scan_iter(match=PRACTICE + "*"):
            client.delete(key)
        client.close()
