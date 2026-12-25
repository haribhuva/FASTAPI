# Lesson 82: Solutions

## Easy

1. Yes. Each copy knows only a part of the searches.
2. No. It is the same everywhere, and never changes.
3. Yes. The picture is on one machine, and the others do not find it. Save such files in a common place. (With several copies on **one** machine, a common folder is enough.)
4. Yes. Each member gets three letters.
5. No. Each copy makes its own, and they are all the same.

## Medium

`my_scale.py`:

```python
import math


def most_visits(copies: int, own_ms: float, alone_ms: float) -> float:
    all_copies = copies * 1000 / (own_ms + alone_ms)
    common_part = 1000 / alone_ms
    return min(all_copies, common_part)


def useful_copies(own_ms: float, alone_ms: float) -> int:
    return math.ceil((own_ms + alone_ms) / alone_ms)


if __name__ == "__main__":
    for copies in (1, 2, 4, 6):
        print(copies, round(most_visits(copies, 4, 2)))
    print("useful:", useful_copies(4, 2))
```

It prints 167, 333, 500 and 500, and 3 useful copies.

We measured 140, 283, 362 and 382. All are lower, because our formula knows no other costs: the pause of 2 ms takes a little longer in reality, and each lock must be asked for and given back over a connection. With 4 and 6 copies, there are always some that wait. While the lock goes from one to the next, nobody works. So the common part is a little longer than 2 ms, and this lowers the limit for all.

## Hard

`my_turn.py`:

```python
from app.cache import Cache


def my_turn(cache: Cache, day: str) -> bool:
    name = f"{cache.prefix}letters:{day}"
    # Two days, so that the name does not disappear while it is still today.
    return bool(cache.client.set(name, 1, nx=True, ex=2 * 86_400))
```

`test_my_turn.py`:

```python
from concurrent.futures import ThreadPoolExecutor

from app.practice_redis import practice_cache
from lessons.lesson_82_scaling.my_turn import my_turn


def test_only_one_gets_the_turn() -> None:
    with practice_cache() as cache, ThreadPoolExecutor(8) as pool:
        answers = list(pool.map(lambda _: my_turn(cache, "2026-03-01"), range(8)))
        assert answers.count(True) == 1
        assert my_turn(cache, "2026-03-02")
```

2. Then no letters go out on this day, because everybody else has heard "no" already. And Redis may forget the name, so in rare cases two copies hear "yes". A better way: write each letter as a **job** into the database, with a rule that it exists only once. A worker does it, and if the worker dies, another one takes over. That is lesson 83.

## Quiz

1. Every copy can answer every visit, because nothing that matters is only in its memory.
2. Everything works. It only lets too many through, and nobody complains about that.
3. Nothing else can run between looking and writing. So two copies cannot take the same token.
4. When all wait for the same thing, such as the database. Then there are only more who wait.
5. Up: no change of the code. Out: if one machine dies, the others go on.
