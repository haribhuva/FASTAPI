# Lesson 100: Finish and load test the Smart Library

After this lesson you can say how many visitors your app can serve, prove it, and say what fails first.

> You need PostgreSQL and Redis for this lesson: `docker compose up --detach --wait`. Test only your own app. A load test against a foreign website is an attack.

## 1. The problem

Somebody asks: "How many visitors can your library serve?"

"It is quick," you say. "I have just tried it."

You tried it alone, with three books. On Monday, the newspaper writes about the library. Then hundreds come at once, there are 100,000 books on the shelves, and you find out in front of everybody.

## 2. First principles

A **load test** sends many visitors to your app, and writes down how long they wait. It is a rehearsal, before the real evening. Three things make it honest:

1. **A full library.** Many mistakes are invisible with three books.
2. **Real visitors.** Most of them look, some search, and few borrow. A test with only one page tells you about this one page.
3. **They come when they want.** In lesson 70, you learned: a polite tester waits for the answer before sending the next visitor. So when the app is slow, fewer visitors come, and the bad time is hardly seen. Ours come at fixed times, also if the app is standing still.

And before the test, you need a **goal**. Ours:

> 95 of 100 visits are answered within 200 ms, and at most one in a thousand gets no good answer.

(So the p95 is at most 200 ms, lesson 70.) Write it down **first**. Afterwards, every number looks fine.

**In the library:** before the opening day, you ask all your friends to come at 10 o'clock, to borrow and to ask, while the shelves are full. Three friends and one shelf show nothing.

**Where this picture stops being accurate:** friends get tired, and leave when the queue is too long. Our visitors wait for up to 10 seconds. And real people press the button again when nothing happens. Then there are even more of them.

## 3. Make it work

The first test that everybody writes: one visitor after another, always the same page, and three books. [step1_works.py](step1_works.py) does it with the real app:

```bash
uv run python -m lessons.lesson_100_load_test.step1_works
```

```text
77 visits in each second, and the longest took 49 ms
```

77 in each second! That is more than six million in a day. Can we stop here?

## 4. Make it break

[step2_breaks.py](step2_breaks.py) takes the app as it was yesterday. But now there are 100,000 books, 20,000 members and 150,000 reviews. 50 mixed visitors come each second, so **fewer** than the 77. (Filling the shelves needs about 20 seconds.)

```bash
uv run python -m lessons.lesson_100_load_test.step2_breaks
```

```text
50 came each second, 9 were served
results: {'good': 151, '503': 16, 'too slow': 133}
              count      p50      p95      p99      max  ms
best             29    637.0  10005.2  10006.0  10006.0
book             70   5630.5  10003.6  10005.2  10005.2
borrow           15    406.0  10003.6  10003.6  10003.6
list             75   5242.0  10003.2  10007.4  10007.4
my loans         26   5408.4  10004.9  10005.0  10005.0
reviews          32  10001.1  10003.6  10005.1  10005.1
search           53   1656.2  10003.3  10004.0  10004.0
all             300   5279.0  10003.5  10005.2  10007.4
```

How to read this: visitors came for 6 seconds, 300 in all. "Good" also counts "no copy left", because that is an honest answer. A `429`, a `503`, or nothing within 10 seconds is not good. "Served" is the number of good answers, divided by the **whole** time until the last answer. So it can be smaller than what came, although nobody was sent away.

Half of the 300 got no good answer. Even those who only wanted to look at one book mostly waited for more than 5 seconds.

**Your result may be better.** In another run, all 300 were served, and only the search was slow, with about 300 ms. The app stood right at the edge of a cliff. Sometimes it falls, and sometimes not. That is the worst kind of app: in your test it works, and on Monday it does not.

We looked for the reason, and found **two** mistakes.

### Mistake 1: the search reads all books

`GET /books?word=Tolstoy` looks for a word **in the middle** of a title. In lesson 41, we said: a normal index cannot help there. So PostgreSQL reads all 100,000 titles, and that needs 200 to 300 ms. With three books, nobody could notice.

### Mistake 2: everything waits for everything

This one is worse. To understand it, you must know: FastAPI does not keep one thread for the whole visit. The session, the check of the login and the route each borrow a thread, and give it back. The **connection** stays with the visitor in between. So a visitor can have a connection, and no thread.

We asked the app, while it stood still, what each of its threads was doing:

- 40 threads were waiting for a connection to the database.
- 5 visitors had a connection. There are only 5 (lesson 46). They needed a **thread** to go on.
- There are only 40 threads (lesson 20), and all of them were waiting.

Nobody was working, so the processor had nearly nothing to do.

```mermaid
flowchart LR
    A[5 visitors have a connection] -->|need a thread| B[40 visitors have a thread]
    B -->|need a connection| A
```

This is a **deadlock**, as in lesson 40. But this time it is not between two rows in the database. It is between two supplies in our own app. After 5 seconds, some give up, and at once the next ones take their threads.

All tests were green, for 60 lessons. It appears only when more than 40 visitors are inside at once. **Our normal tests could not show this, because they never have 40 visitors at once.**

## 5. Make it right

### An index for the middle of a word

PostgreSQL has an extension for this: `pg_trgm`. It cuts each title into groups of three letters, for example `tol`, `ols`, `lst`. (Three letters are called a **trigram**.) An index of the kind GIN (lesson 93) knows for each group in which titles it is. From [app/models.py](../../app/models.py):

```python
Index(
    "ix_books_title_parts",
    "title",
    postgresql_using="gin",
    postgresql_ops={"title": "gin_trgm_ops"},
)
```

Now a rare word needs about 2 ms instead of about 250.

(Our first try did **not** work: we made the index for `lower(title)`. But SQLAlchemy writes `ILIKE`, and this index did not fit. `EXPLAIN` showed it at once. So always look whether your index is used, lesson 41.)

### A door with 30 places

For the deadlock, more threads or more connections would only move the cliff. The rule that removes it:

> **Let fewer visitors in than you have threads.** Then there is always a free thread for whoever has a connection.

From [app/database.py](../../app/database.py):

```python
async def get_place(places: Places) -> AsyncIterator[None]:
    """Wait at the door for a place. This is async, so waiting needs no thread."""
    try:
        async with asyncio.timeout(PATIENCE):
            await places.acquire()
    except TimeoutError:
        raise LibraryBusyError from None
    try:
        yield
    finally:
        places.release()
```

`places` is a **semaphore**: a counter of free places. `acquire` takes one, or waits until one is free. `release` gives it back. The seats for the AI (lesson 87) work in the same way. Ours has 30 places. Everybody who needs the database goes through this door first. Two things are important:

- **Waiting costs nothing.** The function is `async`, so whoever waits does not hold a thread.
- **Nobody waits for ever.** After 2 seconds, there is an honest `503`, "please try again in a moment". This is called **load shedding**: serve some of them well, instead of all of them badly.

### The honest test

[step3_better.py](step3_better.py): the same 50 visitors, and the app of today. After that, more and more, until we miss the goal.

```bash
uv run python -m lessons.lesson_100_load_test.step3_better
```

```text
50 came each second, 50 were served
results: {'good': 300}
              count      p50      p95      p99      max  ms
best             29      9.7     58.8     68.8     68.8
book             70     14.2     48.6     86.1     86.1
borrow           15     55.3    183.5    183.5    183.5
list             75     14.2     71.8    122.7    122.7
my loans         26     21.9     66.1     80.9     80.9
reviews          32     17.4     54.8     94.7     94.7
search           53     16.4     43.9    103.4    103.4
all             300     16.4     68.8    122.7    183.5

60 each second: p95 30 ms, failed 0.0%
80 each second: p95 275 ms, failed 0.0%
one process keeps the goal up to 60 visits each second
```

### Your own app, from outside

The tool is now a part of the app: [app/load_test.py](../../app/load_test.py). Start the app in one window, but **for this test** without the limit for one address. Otherwise you measure only the limit (lesson 52):

```bash
LIBRARY_BURST_OF_REQUESTS=1000000 uv run uvicorn app.main:app --no-proxy-headers --no-access-log
```

And in a second window:

```bash
uv run python -m app.load_test --visits-per-second 20 --seconds 10
```

It only reads, so it changes nothing. And it refuses every address that is not your own computer.

This small test asks only for lists, single books and the best books. By default, it knows the books 1 to 3. Use `--books` for your highest number. If you write down a result, also write how many books you had, and that nobody searched or borrowed.

## 6. Make it fast

What do more processes bring? The test takes less than two minutes, and in this time you should do nothing else on your computer.

```bash
uv run python -m lessons.lesson_100_load_test.measure
```

Our computer has 6 cores. The tester, PostgreSQL and a browser run on the same ones. So we ran it twice, and here are both numbers:

| | Came each second | Served | p95 | No good answer |
|---|---|---|---|---|
| The tester itself, a page with nearly no work | 200 | 200, 200 | 34, 210 ms | 0 % |
| 1 process | 60 | 60, 60 | 46, 47 ms | 0 % |
| 1 process | 80 | 75, 79 | 656, 128 ms | 0 % |
| 1 process | 150 | 65, 54 | 2.7, 2.8 s | 32, 43 % |
| **1 process, without the door** | 150 | **2, 2** | 10 s | 93, 94 % |
| 2 processes | 120 | 120, 120 | 30, 32 ms | 0 % |
| 4 processes | 160 | 159, 159 | 140, 71 ms | 0 % |
| 4 processes | 200 | 200, 136 | 58 ms, 2.3 s | 0 % |

Three things to see:

1. **The door.** With far too many visitors and without the door, the app serves 2 in each second, although the new index is there. With the door, it serves more than 50, and says "try again" to the others.
2. **Near the limit, the numbers jump.** At 200 with 4 processes, one run was fine, and the next one was bad. So never promise the last number that has worked once. Promise one that works **every time**.
3. **The first line is about our tool.** If the tester itself were slow, we would blame the app for it. At 200 in each second, it still kept up. But once it had 210 ms at the p95, so for higher speeds, it should run on a computer of its own.

### The answer

> On this computer, with 100,000 books, the Smart Library kept its goal at **60 visits each second with one process, 120 with two, and 160 with four**, in both of our short runs.

This is honest, but it is not yet a promise. A run of 5 seconds has only 300 visits. For "one in a thousand", you need several thousand. So before you promise it to anybody, let the test run for some minutes, several times, and leave a reserve.

How many people is that? If somebody clicks every 10 seconds, 60 visits each second are 600 people at the same time. The 10 seconds are our guess. Look into your own log, and count.

**What fails first?** We think it is the computing power of the app. In step 1, one visit needed 13 ms, and a part of this is calculation. Python uses only one core at a time (lesson 20). And two processes also managed twice as many visitors. With four, the six cores must serve the app, PostgreSQL and the tester together. We did not measure the processor itself. Look at it with `top` during the test.

**How does it fail?** First everybody waits longer. Then some get a `503` after 2 seconds. When the crowd has gone, all is well again, without a restart.

## 7. Trade-offs

| Choice | What it costs | When it is wrong |
|---|---|---|
| A `503` after 2 seconds | Some are sent away who would have waited | If each visit is worth much. Then let them wait in a queue (lesson 83) |
| The index for parts of words | 4.7 MB, and each new title takes a little longer | If nobody searches |
| Tester and app on one computer | They take the cores from each other. The real limit is probably higher | If you need an exact number. Then use two computers |
| A short test of a few seconds | It does not find what goes wrong slowly, such as memory that is never given back | Before a really important day. Then let it run for an hour |

**Is the library finished?** It has everything that we planned. An app is never quite finished. But now you know its limit, and that is worth more than one more feature.

## What changed in the Smart Library

- [app/database.py](../../app/database.py): the door with 30 places. [app/errors.py](../../app/errors.py): `LibraryBusyError`.
- [app/models.py](../../app/models.py) and the migration `0007`: the index for the search. Run `uv run alembic upgrade head`.
- [app/load_test.py](../../app/load_test.py) is new.

## Remember

- First the goal, then the test.
- Full shelves, mixed visitors, and nobody waits politely.
- Whoever holds one thing and waits for another one can stop the whole house.
- Better an honest "no" for some than silence for all.
- Promise only what works every time.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [PostgreSQL: pg_trgm](https://www.postgresql.org/docs/16/pgtrgm.html)
- [Google SRE Book: Handling Overload](https://sre.google/sre-book/handling-overload/)
- `reference/fastapi/docs/en/docs/advanced/advanced-dependencies.md`, about limits for a dependency. FastAPI has one built in (`max_concurrency`). It waits without an end, so we wrote our own.
- We saw the deadlock with a list of all threads, during a test with 100 visitors each second.
- Other programs were running on our computer during all tests.
- [test_lesson.py](test_lesson.py) checks the tool, the goal and the index. [app/test_database.py](../../app/test_database.py) checks the door.
