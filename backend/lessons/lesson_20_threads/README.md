# Lesson 20: Threads and the full thread pool

After this lesson you can choose between `def` and `async def`, separate waiting from working, and protect things that several threads share.

## 1. The problem

In lesson 19, a normal `def` saved us. The slow page ran in a helper thread, and nobody else was frozen.

Then a hundred visitors come at once, and all use the slow page. Suddenly even the quick page takes almost two seconds. Nothing blocks the event loop.
So what is it this time?

## 2. First principles

### How many hands are there?

A **thread** is one line of work inside a program. A program can have several, and they share its memory.

FastAPI does not make a new thread for each visitor. It keeps a small group of them and uses them again and again. Such a group is a **thread pool**. By
default it has **40** threads.

If all 40 are busy, visitor 41 stands in a queue. That is true for **every** normal `def` function of the app, because they all share one pool.

### Waiting or working?

Lesson 13 separated two things. The difference matters here too:

- **Waiting** (for a network, a disk, a database) is often called **I/O**. The letters stand for input and output. Many threads can wait at once.
- **Working** (calculating) is often called **CPU work**. The CPU is another name for the processor.

A processor has several **cores**. Each core can do one job at a time. Ours has 6.

In the normal Python, only **one** thread of a program can run Python code at any moment. A rule inside Python, the **GIL**, makes sure of that. While a thread
waits, it lets the others run. While it works, the others must take turns with it.

For work that really runs at the same time, we need several **processes**. A process is a whole running program with its own memory. Two processes do not
share a GIL.

| The function... | Use |
|---|---|
| waits, and its tool supports `await` | `async def` |
| waits, and its tool blocks | a normal `def` |
| works for a long time | `async def`, and another process does the work |
| does a tiny thing | either one |

**In the library:** forty clerks can wait on forty telephones. But there is only one pen. If forty clerks must write, they pass it around. To write twice as
fast, open a second office with its own pen.

**Where this picture stops being accurate:** the clerks pass the pen on many times a second, in the middle of a word. That causes the third problem below.

## 3. Make it work

[step1_works.py](step1_works.py) serves visitors with 40 threads. Each visitor needs half a second of waiting:

```python
def ask_with_threads(visitors: int, threads: int) -> float:
    """Serve all visitors with this many helper threads, and return the seconds."""
    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=threads) as pool:
        list(pool.map(ask_old_service, range(visitors)))
    return time.perf_counter() - start
```

`ThreadPoolExecutor` is Python's own thread pool. `pool.map(work, items)` calls `work` once for each item, spread over the threads. `list(...)` collects all
answers, so we wait until every one is ready. `range(visitors)` gives the numbers from 0 up to, but not including, `visitors`. In the last lines of the file, `:4` makes a
number four places wide.

```bash
uv run python lessons/lesson_20_threads/step1_works.py
```

```text
   1 visitors, 40 threads: 0.5 seconds
  40 visitors, 40 threads: 0.5 seconds
  41 visitors, 40 threads: 1.0 seconds
  80 visitors, 40 threads: 1.0 seconds
 120 visitors, 40 threads: 1.5 seconds
```

Forty visitors are as quick as one. Visitor 41 has to wait for a free thread, and needs twice as long.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) has three mistakes. You need many visitors at once to see them, so [measure.py](measure.py) plays the visitors.

**Mistake 1: one slow page uses up all threads.**

```python
@app.get("/slow")
def slow() -> dict[str, str]:
    time.sleep(1)
    return {"message": "At last"}
```

A hundred visitors ask for `/slow`. They need three rounds of the 40 threads. The page `/quick` is a normal `def` too, so it stands in the **same** queue. It
gets a thread when the third round starts, after 2 seconds. We asked a little later than the others, and still waited 1,776 milliseconds.

**Mistake 2: threads for work.**

```python
@app.get("/count")
def count() -> dict[str, int]:
    return {"total": add_up(5_000_000)}
```

This works without waiting. More threads do not make it faster, as section 6 shows.

**Mistake 3: two threads take the last copy.**

```python
if COPIES["left"] == 0:
    return {"message": "Sorry, no copy is left"}
time.sleep(0.01)  # a little work between looking and taking
COPIES["left"] -= 1
```

There is one copy. Ten visitors borrow it at the same moment, and nine or **all ten** hear "Enjoy your book".

Follow two threads. The first looks and sees one copy. Before it takes the copy, the second looks, and sees it too. Both take it. When the result depends on who
comes first, we call it a **race condition**.

The `time.sleep(0.01)` stands for some work between looking and taking, and makes this easy to see. Without it, you may never see the mistake on your computer. But
Python does not promise that, and real code usually does something between the two steps. A mistake that hides in your tests is the worst kind.

## 5. Make it right

[step3_better.py](step3_better.py) repairs all three.

### 1. A limit for the slow service

```python
old_service_limit = CapacityLimiter(10)


@app.get("/slow")
async def slow() -> dict[str, str]:
    answer = await anyio.to_thread.run_sync(ask_old_service, limiter=old_service_limit)
    return {"message": answer}
```

`anyio` is the package that gives FastAPI its helper threads. `run_sync` hands a blocking function to a thread, as `run_in_threadpool` does. But here we also
choose **how many** may run at once.

`CapacityLimiter(10)` allows 10. The other visitors wait at the `await`, and waiting there costs no thread. These 10 are counted separately from the 40, so
the slow visitors no longer take the threads that `/quick` needs.

A limit also protects the old service. A hundred questions at once might be too much for it.

### 2. Processes for work

```python
def open_workers() -> Iterator[ProcessPoolExecutor]:
    """Start two extra Python programs with the app, and stop them with it."""
    with ProcessPoolExecutor(max_workers=2) as workers:
        # They start at their first job, so we give each a tiny one now.
        list(workers.map(add_up, [1, 1]))
        yield workers


Workers = Annotated[ProcessPoolExecutor, Depends(open_workers, scope="lifespan")]


@app.get("/count")
async def count(workers: Workers) -> dict[str, int]:
    future = workers.submit(add_up, 5_000_000)
    return {"total": await asyncio.wrap_future(future)}
```

`open_workers` is a lifespan dependency, as in lesson 18. `submit` sends the function and its value to another process. It gives back a **future** at once: a receipt for an
answer that comes later. Thread pools have `submit` too.

`future.result()` would wait for the answer, but it blocks. In a normal `def`, each visitor would then hold one of the 40 threads, and mistake 1 would be back.
`asyncio.wrap_future(future)` lets us `await` the answer, so the visitor waits without a thread.

### 3. A lock around things that threads share

```python
copies_lock = threading.Lock()


@app.post("/borrow")
def borrow() -> dict[str, str]:
    with copies_lock:
        if COPIES["left"] == 0:
            return {"message": "Sorry, no copy is left"}
        time.sleep(0.01)
        COPIES["left"] -= 1
        return {"message": "Enjoy your book"}
```

A **lock** is like the key to a small room. Only one thread can hold it. The others wait at `with` until it is free. So looking and taking become one step, and
nobody can come in between. Now exactly one of the ten visitors gets the book.

Keep the part under a lock short. Everybody waits outside.

**This lock works only inside one process.** If you run the app twice, each has its own memory and its own lock. In lesson 39, the database will do this job for
all of them.

**Why it works:** each kind of trouble has its own answer. Scarce threads get a limit, work gets more processes, and shared things get a lock.

## 6. Make it fast

```bash
uv run python lessons/lesson_20_threads/measure.py
```

It takes about a minute, and your computer will be busy. On ours (6 cores, 14 GB of memory, Python 3.14.4):

| `/quick`, while 100 visitors use `/slow` | Time | The last copy was lent |
|---|---|---|
| Before: `step2_breaks` | 1,775.8 ms | 10 times |
| After: `step3_better` | 9.8 ms | once |

The 100 slow visitors pay for this. With 10 at a time and one second each, the last one waits about ten seconds. A limit does not create speed. It decides **who**
waits.

Four long counts:

| Way | Time |
|---|---|
| One after another | 7.04 seconds |
| 4 threads | 6.88 seconds |
| 4 processes | 1.83 seconds |

Four threads hardly help, because they share one GIL. Four processes are almost four times as fast. That
works because our processor has 6 cores. More processes than cores do not help.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| A normal `def` | One of 40 threads for each visitor | When very many visitors wait long. Look for a tool with `await` |
| A larger thread pool | More memory, and more questions at once for the service behind it | When that service cannot take more |
| A `CapacityLimiter` | The visitors of the slow page wait longer | When nothing is scarce |
| Processes | Each needs its own memory, and data must be sent to it | For small jobs. The sending takes longer than the work |
| A lock | Others wait | When nobody changes the thing while others use it |

For very long work, no visitor should wait at all. Lesson 23 shows what to do then.

There is also a newer kind of Python without a GIL. It is a separate installation, and our course uses the normal one.

## What changed in the Smart Library

The app had a race condition of its own. To add a book, it looks for the highest number, and then saves the book under the next one. Two visitors at the same moment
could get the **same** number, and one book would disappear.

[app/books.py](../../app/books.py) and [app/members.py](../../app/members.py) now use a lock around these two steps (until lesson 31, in which the database takes over this work):

```python
with books_lock:
    book_id = max(BOOKS, default=0) + 1
    book = Book(id=book_id, **new_book.model_dump())
    BOOKS[book_id] = book
```

There was a second mistake. `GET /books` goes through the dictionary in a loop. If another visitor adds a book in that moment, Python stops the loop with
`RuntimeError: dictionary changed size during iteration`, and the first visitor gets a 500. So `list_books` now makes a copy first, under the same lock:

```python
with books_lock:
    books = list(BOOKS.values())
```

Both mistakes were there since lesson 9, and all tests were green.

## Remember

- `async def` with `await`, or a normal `def`. For long work, another process.
- All normal `def` functions share 40 threads.
- Threads help with waiting, not with working.
- Looking and then changing are two steps. Put a lock around both.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/fastapi/docs/en/docs/async.md`, about `def`, `async def`, and work for the processor
- AnyIO's documentation about [threads](https://anyio.readthedocs.io/en/stable/threads.html), and the installed AnyIO 4.16.0: the default limit is 40
- Python's documentation of [`concurrent.futures`](https://docs.python.org/3/library/concurrent.futures.html)
- All numbers came from real runs. A second run of [measure.py](measure.py) gave 1,762.8 and 6.2 ms for `/quick`, and 7.08, 6.88 and 1.80 seconds for the counts.
- [test_lesson.py](test_lesson.py) checks the behaviour. You do not need to read it yet.
