# Lesson 20: Solutions

## Easy

1. `async def`.
2. A normal `def`.
3. Another process. This is work for the processor.
4. Either one. It neither waits nor works.

## Medium

1. 200 visitors with 40 threads are 5 rounds: 2.5 seconds.
2. With 100 threads there are 2 rounds: 1.0 or 1.1 seconds. Starting 100 threads takes a moment too.
3. Both need about the same time. Only one thread can run Python code at any moment, so eight threads take turns.

## Hard

`my_race.py`:

```python
import threading
import time
from concurrent.futures import ThreadPoolExecutor


class Shelf:
    def __init__(self, copies: int) -> None:
        self.copies = copies
        self.lock = threading.Lock()

    def take(self) -> bool:
        with self.lock:
            if self.copies == 0:
                return False
            time.sleep(0.01)
            self.copies -= 1
            return True


def try_ten_times(shelf: Shelf) -> int:
    with ThreadPoolExecutor(max_workers=10) as pool:
        futures = [pool.submit(shelf.take) for _ in range(10)]
        return sum(future.result() for future in futures)


if __name__ == "__main__":
    print(try_ten_times(Shelf(copies=1)))
```

`test_my_race.py`:

```python
from lessons.lesson_20_threads.my_race import Shelf, try_ten_times


def test_one_copy_goes_to_one_visitor() -> None:
    shelf = Shelf(copies=1)
    assert try_ten_times(shelf) == 1
    assert shelf.copies == 0
```

```bash
uv run pytest lessons/lesson_20_threads/test_my_race.py
```

Without the lock, the number is 10 in most runs, and `copies` ends below zero.

The `return` inside `with` gives the lock back too, as you saw in lesson 5.

## Quiz

1. All 40 helper threads were busy with `/slow`. `/quick` is a normal `def` too, so it had to wait for a free one.
2. Only one thread of a process can run Python code at any moment.
3. The result depends on which of two workers comes first.
4. Only one thread at a time can be inside. A second copy of the app has its own memory and its own lock, so it is not stopped.
5. The visitors of the slow page. They wait longer, and everybody else stays quick.
