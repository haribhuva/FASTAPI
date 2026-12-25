# Lesson 73: Cache stampede and HTTP caching (optional)

After this lesson your cache survives the moment in which a popular answer expires. And browsers ask you less often.

## 1. The problem

The list of the best books is remembered for 60 seconds. It works wonderfully. But once each minute, the whole library stands still for some seconds.

Always at the moment when the answer is **gone**.

## 2. First principles

A cache holds a crowd back from the database, like a dam. When the answer expires, the dam has a hole. **All** visitors who come now find nothing. And all of them do the obvious thing: they ask the database. The same question, fifty times, at the same moment.

This is called a **cache stampede**. (A stampede is a herd that runs off all at once.)

The more popular the page, and the slower the question, the worse it gets. So it hits exactly the answers that you cached for good reasons.

**In the library:** the board with the best books is empty. Fifty people see it, and all fifty run into the archive to count reviews. One would have been enough.

**Where this picture stops being accurate:** people see each other running. Requests do not know of each other. We have to tell them.

## 3. Make it work

[step1_works.py](step1_works.py) is the cache from lesson 72. To keep the lesson small, it lives in memory, and the database is a pretend one that needs 0.2 seconds. It counts how often it is asked.

```bash
uv run python -m lessons.lesson_73_stampede.step1_works
```

```text
50 visitors, one after another. Questions: 1
```

## 4. Make it break

The same code, and the same 50 visitors. But they come together:

```bash
uv run python -m lessons.lesson_73_stampede.step2_breaks
```

```text
50 visitors at the same moment. Questions: 50
longest wait: 0.2 s
```

Fifty questions instead of one. Our pretend database has endless power, so nobody waits longer. A real one has not. You will see it in section 6.

## 5. Make it right

### Only one asks

From [step3_better.py](step3_better.py):

```python
with only_one:
    # While we waited for the lock, somebody else may have done the work.
    found = memory.get("best")
    if found is not None:
        return found
    answer = database.best_books()
    memory.set("best", answer, seconds)
    return answer
```

`only_one` is a `Lock` (lesson 20). The first visitor goes in and asks. The other 49 wait at the door. When they come in, they **look again**, and the answer is there.

The second look is the important part. Without it, all 50 would still ask, only one after another. That would be even worse.

```bash
uv run python -m lessons.lesson_73_stampede.step3_better
```

```text
50 visitors at the same moment. Questions: 1
longest wait: 0.2 s
first:  200 8500 bytes
second: 304 0 bytes
```

### The browser has a cache too

The quickest request is the one that nobody sends. Each browser has a cache of its own. **You** tell it with a header what it may keep:

| Header | What it says |
|---|---|
| `Cache-Control: public, max-age=60` | Everybody may keep this for 60 seconds, without asking |
| `Cache-Control: private, max-age=60` | Only the browser of this visitor may keep it |
| `Cache-Control: no-store` | Nobody may keep this |

After 60 seconds, the browser must ask again. But perhaps nothing has changed. For this, there is the **ETag**: a short fingerprint of the page.

1. The first answer carries `ETag: "3f1c..."`.
2. Later the browser asks: "I have `3f1c...`. Is it still right?" (`If-None-Match`)
3. If yes, we answer **304 Not Modified**, without the page.

You see it in the last two lines: 8,500 bytes the first time, and 0 the second time.

**Careful with `public`.** Between you and the visitor there may be other caches, which serve many people. If a page with private data is marked `public`, strangers may get to see it. This is the mistake with the key from lesson 72 again, only outside of your house.

## 6. Make it fast

The same crowd with a real PostgreSQL, half a million reviews, and a pool of 10 connections:

```bash
uv run python -m lessons.lesson_73_stampede.measure
```

Our computer: 6 cores, 14 GB of memory, Python 3.14.4.

| | Questions | The longest wait |
|---|---|---|
| Without a lock | 50 | 3.75 s |
| With a lock | **1** | **0.28 s** |

Without the lock, the 50 questions take the processor away from each other, and stand in line for the 10 connections. In this time, **all other pages** of the library find no connection either.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| A lock in the app | Each copy of the app asks once. With four copies, that is four questions, not 200 | If even four are too many |
| A lock in Redis | More code, and somebody must open it again if its owner dies | With only a few copies of the app. Four questions do no harm |
| Make the answer **before** it expires | Somebody works, even if nobody asks | For pages that are rarely visited |
| `max-age` | You **cannot** take the answer back. A correction arrives only after this time | If a change must be seen at once |
| `ETag` | You still make the page, to know its fingerprint. It saves only the way | For small answers |

If many keys are made at the same time, they also expire at the same time. Then add some chance to the end: 60 seconds, plus 0 to 10. We come to this idea again in lesson 74.

## What changed in the Smart Library

- [app/cache.py](../../app/cache.py) has one lock for each key, and looks a second time.
- `GET /books/best` sends `Cache-Control: public, max-age=30`. So the list can be 30 seconds old in a browser, even after a correction. For a list of favourites, that is fine. For loans, it would not be.

## Remember

- A cache is weakest at the moment when a popular answer expires.
- One asks, the others wait, and then look **again**.
- The quickest request is the one that nobody sends.
- `public` is only for what everybody may see.
- You cannot call back an answer with `max-age`.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [MDN: HTTP caching](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Caching)
- [MDN: ETag](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/ETag)
- [RFC 9111: HTTP Caching](https://www.rfc-editor.org/rfc/rfc9111)
- In a second run of [measure.py](measure.py), the longest waits were 3.87 s and 0.26 s.
- [test_lesson.py](test_lesson.py) and [app/test_cache.py](../../app/test_cache.py) check the claims.
