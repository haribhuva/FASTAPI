"""Step 3: the copies remember nothing themselves. What counts is in Redis."""

from app.practice_redis import practice_cache
from lessons.lesson_82_scaling.library import Copies, try_it


def survives_a_restart(copies: Copies) -> int:
    ticket = copies.visit("/login?name=Ravi", "POST")[1]
    copies.stop()
    copies.start()
    return copies.visit(f"/me?ticket={ticket}")[0]


if __name__ == "__main__":
    with practice_cache() as cache, Copies([8863, 8864], cache.prefix) as copies:
        visits, allowed = try_it(copies)
        print("two copies, after the login:", visits)
        print("visits that the limit of 5 let through:", allowed)
        print("after a restart of all copies:", survives_a_restart(copies))
