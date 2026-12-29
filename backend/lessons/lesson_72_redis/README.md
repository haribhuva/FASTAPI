# Lesson 72: Redis, caching and invalidation

After this lesson your app can remember expensive answers, and you know how to keep it from telling old news.

> **What was checked, and what was not.** All programs and numbers come from real runs with PostgreSQL 16.16 and Redis 8.12.2, both started directly on a computer, without Docker. In December 2026, we also ran the real `docker` commands on one computer: the cache starts, and the app works with it.

## 1. The problem

The start page of the library shows the best books. To find them, the database reads **all** reviews, half a million of them. That takes 174 milliseconds.

The list changes a few times each day. But the page is opened a hundred times each second. So the database works out the same answer again and again.

## 2. First principles

Work that was done once need not be done again, if the answer is still **right**.

A place for ready answers is called a **cache**. (Say "cash".) You ask it with a **key**, a name such as `best_books`.

- The answer is there: a **hit**. Quick.
- It is not there: a **miss**. Then ask the database, and put the answer into the cache.

Everything difficult is in the words "still right". The cache **remembers** an answer. If the database changes, the remembered answer knows nothing about it. To throw away a remembered answer that is no longer right is called **invalidation**.

**Where do we keep it?** A dictionary in Python would be quickest. But if the app runs four times, there are four dictionaries, and each one may say something else. So we take **Redis**: a small server that keeps keys and values in its memory. All copies of the app ask the same one.

**In the library:** a board at the entrance says: "The best books this week." Nobody has to count the reviews for each visitor. But somebody must wipe the board when the list changes.

**Where this picture stops being accurate:** a visitor sees the date on the board. A visitor of your app does not know that an answer is a minute old.

```mermaid
flowchart LR
    V[visitor] --> A[app]
    A -->|1. do you know it?| R[(Redis)]
    A -->|2. only if not| D[(PostgreSQL)]
    A -->|3. remember this| R
```

## 3. Make it work

### Start Redis

[compose.yaml](../../compose.yaml) has a second box now:

```yaml
  cache:
    image: redis:8.12.2
    command: redis-server --save "" --maxmemory 100mb --maxmemory-policy allkeys-lru
    ports:
      - "127.0.0.1:6380:6379"
```

- `--save ""`: write nothing to the disk. After a restart, Redis is empty. A cache may be.
- `--maxmemory 100mb`: everything needs an end (lesson 52).
- `allkeys-lru`: if the memory is full, throw away what nobody has used for a long time.
- `127.0.0.1:`: only this computer. Our Redis has no password. **Never open it to the internet.**

Copy the line `LIBRARY_REDIS_URL` from [.env.example](../../.env.example) into your `.env`. Then:

```bash
docker compose up --detach --wait
uv sync
```

`uv sync` installs `redis`, the package with which Python talks to Redis.

### Ask the cache first

From [step1_works.py](step1_works.py):

```python
found = redis.get(KEY)
if found is not None:
    return json.loads(found)
answer = ask_database(engine)
redis.set(KEY, json.dumps(answer))
return answer
```

Redis keeps only texts and bytes. So we turn the answer into JSON, and back again.

```bash
uv run python -m lessons.lesson_72_redis.step1_works
```

```text
before: None
first:  [[2, 5.0], [7, 5.0], [12, 5.0]]
Redis:  b'[[2, 5.0], [7, 5.0], [12, 5.0]]'
second: [[2, 5.0], [7, 5.0], [12, 5.0]]
```

Each pair is the number of a book, and its stars. The second answer came from Redis.

The lessons use a corner of their own in Redis: each key begins with `practice:`. At the end, they delete only these keys.

## 4. Make it break

```bash
uv run python -m lessons.lesson_72_redis.step2_breaks
```

```text
the best book in the database: [7, 5.0]
the best book in the cache:    [2, 5.0]
seconds until it is forgotten: -1
Ben asks:  ['Divorce for beginners']
Asha asks: ['Divorce for beginners']
Redis is gone: ConnectionError
```

1. **Old for ever.** Book 2 got 300 bad reviews. The database knows it, and the cache does not. And `-1` means: this key has no end.
2. **The wrong reader.** The key was `my_loans`. It does not say **whose** loans. Ben asked first, so Asha sees his. This is the worst mistake that a cache can make, and it is a security hole (lesson 58).
3. **A helper becomes a duty.** Redis is gone, and now the page is broken. Before we had a cache, it was only slow.

## 5. Make it right

### Every answer has an end

```python
redis.set(key, answer, ex=60)
```

After 60 seconds, Redis deletes the key by itself. This time is called **TTL**, "time to live". It is your net: whatever else goes wrong, no answer is older than that.

### A change deletes the answer

From [step3_better.py](step3_better.py):

```python
def review_badly(cache: Cache, engine: Engine, book_id: int) -> None:
    add_bad_reviews(engine, book_id)  # commits at its end
    cache.forget("best")  # and only then we forget
```

**The order matters.** If you forget **before** the commit, somebody asks in between, gets the old answer, and saves it again.

We delete the answer, and do not write a new one. The next visitor makes it, if anybody comes at all.

### The key says everything that the answer depends on

If the answer is different for each member, the number of the member belongs into the key: `loans:7`. The same is true for the page, the search word and the language. Best of all: do not cache private things at all, unless you must.

### Redis may be gone

[app/cache.py](../../app/cache.py) has one method for all of this:

```python
try:
    answer = work(self.client)
except RedisError as error:
    logger.warning("no cache: %s", type(error).__name__)
    ...
    return None
```

`work` is a small function that we hand in, such as `lambda redis: redis.get(name)`. So the `try` stands only once in the file, for all commands.

`None` means "I know nothing", exactly as if the key were not there. So the app asks the database. (The three dots belong to lesson 75, and the lock in this file to lesson 73.)

And a time limit, because a Redis that says nothing is worse than one that is gone:

```python
Redis.from_url(url, socket_timeout=0.2, socket_connect_timeout=0.2, retry=None)
```

`retry=None`: no second try. If the cache needs longer than 0.2 seconds, it does not save time any more.

Everything together is in one method, `get_or_make`. From [step3_better.py](step3_better.py):

```python
KIND = TypeAdapter(Books)


def best_books(cache: Cache, engine: Engine) -> Books:
    return cache.get_or_make("best", 60, KIND, lambda: ask_database(engine))
```

It needs four things:

1. the key
2. how many seconds the answer may live
3. the **kind** of the answer. A `TypeAdapter` is a tool of Pydantic for things that are not a model, such as a list or a number. It turns the answer into JSON, and checks it on the way back. For a number, it is `TypeAdapter(int)`.
4. a function that makes the answer. It is called only if nothing is in the cache.

```bash
uv run python -m lessons.lesson_72_redis.step3_better
```

```text
the best book:      [2, 5.0]
seconds to live:    60
after bad reviews:  [7, 5.0]
no cache: ConnectionError
without Redis:      [7, 5.0]
```

(The line `no cache` comes from the log. It may appear at another place in your terminal.)

## 6. Make it fast

```bash
uv run python -m lessons.lesson_72_redis.measure
```

Our computer: 6 cores, 14 GB of memory, Python 3.14.4. App, PostgreSQL and Redis share it.

| | One visitor | 8 visitors at once: served each second | p99 |
|---|---|---|---|
| Best books, database | 174.42 ms | 18 | 819.4 ms |
| Best books, cache | **0.64 ms** | **2,099** | 12.7 ms |
| One book by its number, database | 2.05 ms | | |

Look at the last line too. This question is quick **already**. A cache would save about one millisecond there, and bring all the trouble from step 4. So:

**First repair the question** (index, N+1: part C). Cache only what is still slow, is asked often, and may be a little old.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| Cache with an end (TTL) | Answers may be old for so long | If an old answer does harm: free copies, permissions, money |
| Delete after a change | You must find **every** place that changes the data | If data are changed by other programs too. Then only the end helps |
| Dictionary in the app | Each copy of the app has its own truth | With several copies |
| Redis | One more server to run and to watch | If the database is quick enough |

**A small gap stays.** A visitor reads the old list from the database. Before they save it, somebody else changes a book, commits, and forgets the key. Now the first visitor saves the old list. It happens rarely, and the end after 60 seconds repairs it. In the exercises, you make it happen.

**Is the hit rate good?** That is the part of all questions that find an answer in the cache. If it is low, the cache only costs time.

## What changed in the Smart Library

- `GET /books/best` in [app/books.py](../../app/books.py) is new: the ten books with the most stars, with at least three reviews. It is cached for 60 seconds.
- A new review, and a corrected or deleted book, delete the answer.
- [app/cache.py](../../app/cache.py) works without Redis too. If `LIBRARY_REDIS_URL` is empty, it asks the database each time.
- [app/practice_redis.py](../../app/practice_redis.py) lends the tests a corner of Redis.
- The key is `best_books:1`. If the form of the answer changes one day, it becomes `best_books:2`. Then a new app never reads an answer of the old one.

`GET /loans` is **not** cached. It is private, it must be right, and it is quick.

## Remember

- A cache holds old answers. The hard part is to throw them away in time.
- Give every key an end.
- First commit, then forget.
- The key must name everything that the answer depends on, above all the member.
- The app must work without the cache.
- Repair the question before you cache it.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [Redis: SET](https://redis.io/docs/latest/commands/set/), about `EX`
- [Redis: Key eviction](https://redis.io/docs/latest/develop/reference/eviction/), about `allkeys-lru`
- [Redis: Security](https://redis.io/docs/latest/operate/oss_and_stack/management/security/)
- [redis-py](https://redis.readthedocs.io/en/stable/), about time limits and retries. We measured both: a Redis that is gone costs 10 ms, and one that says nothing costs 202 ms.
- In a second run of [measure.py](measure.py), the times were 183.77, 0.62 and 2.08 ms.
- [test_lesson.py](test_lesson.py) and [app/test_cache.py](../../app/test_cache.py) check the claims.
