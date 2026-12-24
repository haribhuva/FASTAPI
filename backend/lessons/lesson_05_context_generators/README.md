# Lesson 5: Context managers and generators

After this lesson you can clean up safely after a crash, and handle a huge amount of data
one piece at a time.

There are two ideas here. They look separate, but one Python word, `yield`, connects them.

## 1. The problem

**First problem.** Ravi borrows the key to the reading room. He feels ill and goes home with
the key. Nobody else can enter all day. The problem is not that he became ill. That happens.
The problem is that nobody made sure the key came back.

Programs have the same trouble. They open files and use other shared things. If they fail
halfway, those things may never be given back.

**Second problem.** You must count the pages of a million books. You could carry all of them
to your desk first. Or you could take one, count it, put it back, and take the next.

## 2. First principles

### Cleaning up, whatever happens

Some work comes in three parts: **take** something, **use** it, **give it back**. The third
part must happen even if the second part fails.

Python has a way to promise this. A **context manager** does the "take" step at the start and
the "give back" step at the end. You use it with the word `with`:

```python
with path.open() as file:
    print(file.readline())
```

This is only a piece. `path` stands for the place of a file. The full program is in section 3.

- `path.open()` opens a file, and `file.readline()` reads one line.
- `as file` gives the open file a name. If you do not need a name, you leave `as` out.
- When the lines inside end, Python closes the file. It does this **even if one of those lines
  raises an error**.

You have already used `with` once, in `with pytest.raises(...)`.

### One piece at a time

A function with `return` gives one answer and ends. A **generator** hands over a value with
the word `yield`, and then **pauses**. When you ask for the next value, it continues from the
same place.

```python
def three_titles():
    yield "Dune"
    yield "Emma"
    yield "Kim"
```

A `for` loop asks for one value at a time, until there are none left:

```python
for title in three_titles():
    print(title)
```

This prints Dune, Emma and Kim. **Calling `three_titles()` alone runs nothing yet.** If you
print it, you see something like `<generator object three_titles at 0x...>`. That is not an
error. Use a `for` loop to get the values.

**In the library:** `return` is a clerk who brings the whole trolley. `yield` is a clerk who
hands you one book, waits, and brings the next when you ask.

**Where this picture stops being accurate:** the clerk could start again from the first book.
A generator cannot. When it has finished, it is empty, and you must make a new one.

## 3. Make it work

[step1_works.py](step1_works.py) uses both ideas. As before, the `import` lines are at the top
of the file:

```python
def read_titles(path: Path) -> Iterator[str]:
    """Hand over one title at a time."""
    with path.open() as file:
        for line in file:
            yield line.strip()
```

| Part | Why it is there |
|---|---|
| `Path` | Python's type for the place where a file is kept. |
| `Iterator[str]` | The type hint for "hands over text, one piece at a time". |
| `with path.open() as file` | Makes sure the file is closed at the end. |
| `for line in file` | Reads one line at a time, not the whole file. |
| `.strip()` | Removes the invisible "new line" mark, and spaces, from both ends. |
| `yield` | Hands over one title, then waits. |

```bash
uv run python lessons/lesson_05_context_generators/step1_works.py
```

```text
Read: Dune
Read: Emma
Read: Kim
```

The rest of the file makes a small practice file in a temporary folder.
`tempfile.TemporaryDirectory()` is a context manager too. It deletes the folder at the end. In
`Path(folder) / "books.txt"`, the `/` joins a folder and a file name, and `\n` means "new
line". You do not need to write these yet.

## 4. Make it break

In [step2_breaks.py](step2_breaks.py), only one visitor at a time can use the reading room.
Each visitor locks it, counts some pages, and unlocks it:

```python
def count_pages(room: ReadingRoom, pages: str) -> int:
    room.lock()
    total = int(pages)  # If this fails, the next line never runs.
    room.unlock()
    return total
```

The room refuses a second lock:

```python
def lock(self) -> None:
    if self.locked:
        raise RuntimeError("The room is still locked by somebody else")
    self.locked = True
```

`True` and `False` are Python's "yes" and "no". `RuntimeError` is a general error that means
"this cannot be done now".

Three visitors come. In the file, each one is a pair, such as `("Asha", "310")`. The `for` line
puts the first part in `visitor` and the second in `pages`. Ravi's page count is the word
`many`:

```bash
uv run python lessons/lesson_05_context_generators/step2_breaks.py
```

```text
Asha counted 310
Ravi failed: invalid literal for int() with base 10: 'many'
Meera failed: The room is still locked by somebody else
```

Ravi made a mistake, so his failure is fair. But **Meera did nothing wrong, and she fails
too**. So will every visitor after her.

When `int(pages)` failed, Python left the function at once. The line `room.unlock()` never
ran.

This is a very common way for real apps to stop working. One visitor's bad data keeps something
locked, and later visitors suffer.

## 5. Make it right

Look at [step3_better.py](step3_better.py). We write our own context manager:

```python
@contextmanager
def use_room(room: ReadingRoom) -> Iterator[None]:
    room.lock()
    try:
        yield
    finally:
        # `finally` runs after success and after a crash.
        room.unlock()
```

Here the two ideas meet. This `yield` has no value after it. We need only the **pause**, not a
value. That is why the type hint is `Iterator[None]`: it hands over nothing.

1. Everything **before** `yield` is the "take" step.
2. At `yield`, the function pauses, and the lines inside your `with` run.
3. The `finally` part **after** `yield` is the "give back" step.

`finally` means "do this at the end, whatever happened". There is no `except` here, so the error
is **not** handled. `finally` does its work, and then the error continues to the caller.

**Why `try` and `finally` are needed:** if the work fails, Python brings the error back to the
place where `yield` paused. Without `finally`, the function would stop there, and the room
would stay locked. We would have the same problem again.

`@contextmanager` is a decorator that comes with Python. It lets us use this function with `with`.

Now the counting function cannot forget:

```python
def count_pages(room: ReadingRoom, pages: str) -> int:
    with use_room(room):
        return int(pages)
```

`return` leaves the function, but Python still finishes the `with` first. So the room is
unlocked before the answer is handed back.

```mermaid
flowchart TD
    A["Lock the room"] --> B["Do the work"]
    B -- "it worked" --> C["finally: unlock"]
    B -- "it failed" --> C
    C --> D["The next visitor can enter"]
```

```bash
uv run python lessons/lesson_05_context_generators/step3_better.py
```

```text
Asha counted 310
Ravi failed: invalid literal for int() with base 10: 'many'
Meera counted 288
```

Ravi still gets his error. We did not hide it. But Meera is no longer punished for it.

**The limit:** `finally` cannot run if the computer loses power, or if the whole program is
killed. For that, we need other protection. Databases have one, and we meet it in Part C.

## 6. Make it fast

Now the million books. [measure.py](measure.py) adds up page counts from a file with 1,000,000
lines, in two ways:

- **Everything first:** read all the lines into a list, then add them.
- **One at a time:** read a line, add it, forget it, and read the next.

**Memory** is the fast, limited space where a running program keeps its values. A **megabyte**
(MB) is about one million bytes, and a byte is the space for one simple letter.

```bash
uv run python lessons/lesson_05_context_generators/measure.py
```

This takes about 13 seconds here, because each time is the middle one of 7 tries. One real run:

| Way of reading | Time | Most memory used at once |
|---|---|---|
| Before: everything first | 0.602 s | 53.59 MB |
| After: one line at a time | 0.492 s | 0.15 MB |

Both gave the same total. One at a time used **more than 350 times less memory**.

The time is only a little better. Memory is the real gain. With ten times more books, the
first way needs about ten times more memory. The second way still holds only a small piece of
the file at once.

Now imagine 50 visitors asking for this at the same moment. The first way would need about
2.7 GB (2,680 MB). That is a calculation, not a measurement, but it shows how the
computer that runs an app can run out of memory.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| A context manager | One more piece to write and understand | When there is nothing to give back |
| A generator | You can go through it only once, and you cannot ask for its length | When you need the data several times, or need to sort it. `list(...)` collects all the values into a list |
| Reading one at a time | The file stays open while you work | When the work on each line is very slow and others need the file |

## What changed in the Smart Library

Nothing in `app/` yet. But this lesson prepares three later ones:

- Lesson 16 uses `yield` and `finally` to give each visitor a clean-up step.
- Lesson 31 uses them to give back a shared database tool after every visitor.
- Lesson 45 uses one-at-a-time reading for very large results.

## Remember

- Take, use, give back. Use `with` so that the last part always happens.
- `finally` runs after success and after failure.
- `yield` hands over one value and pauses.
- Read big data one piece at a time.

Now try the [exercises](EXERCISES.md). This is the last lesson about Python alone. Next, we
look at how the internet works.

## Sources and checks

- `reference/fastapi/docs/en/docs/tutorial/dependencies/dependencies-with-yield.md`, which uses
  the same `yield`, `try` and `finally` pattern
- The table comes from one real run of [measure.py](measure.py). A second run gave 0.597 s and
  0.530 s, with the same memory.
- [test_lesson.py](test_lesson.py) checks the failure and the repair. Run it with
  `uv run pytest lessons/lesson_05_context_generators`. You do not need to read it yet.
