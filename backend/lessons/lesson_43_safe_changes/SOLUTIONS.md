# Lesson 43: Solutions

## Easy

1. Quick. But set a `lock_timeout`, because of the queue.
2. **Dangerous.** Nobody can write meanwhile. Use `CONCURRENTLY`.
3. **Dangerous.** 40 million rows stay locked until the end. Do it in batches.
4. Quick. The default is the same for all rows.
5. **Dangerous.** It checks all rows with a strong lock. First `NOT VALID`, then `VALIDATE`.

## Medium

`my_cleanup.py`:

```python
from sqlalchemy import Engine, text


def delete_old(engine: Engine, until: int, size: int = 1_000) -> int:
    some = text(
        "DELETE FROM books WHERE id IN"
        " (SELECT id FROM books WHERE id <= :until ORDER BY id LIMIT :size)"
    )
    transactions = 0
    with engine.connect() as connection:
        while connection.execute(some, {"until": until, "size": size}).rowcount > 0:
            connection.commit()
            transactions += 1
    return transactions
```

`test_my_cleanup.py`:

```python
from sqlalchemy import Engine, text

from lessons.lesson_43_safe_changes.library import fill
from lessons.lesson_43_safe_changes.my_cleanup import delete_old


def test_old_books_go_in_three_steps(postgres: Engine) -> None:
    fill(postgres, books=5_000)
    assert delete_old(postgres, until=2_500) == 3
    with postgres.connect() as connection:
        assert connection.scalar(text("SELECT count(*) FROM books")) == 2_500
        assert connection.scalar(text("SELECT min(id) FROM books")) == 2_501
    assert delete_old(postgres, until=2_500) == 0
```

Three: 1,000, 1,000 and 500. You can stop this job at any time, and start it again later. It simply goes on.

## Hard

`my_rule.py`:

```python
from sqlalchemy import Engine

from lessons.lesson_41_indexes.library import do
from lessons.lesson_43_safe_changes.library import outside_a_transaction
from lessons.lesson_43_safe_changes.step3_better import change_politely


def add_title_rule(engine: Engine) -> None:
    change_politely(
        engine,
        "ALTER TABLE books ADD CONSTRAINT title_is_there"
        " CHECK (length(title) >= 1) NOT VALID",
    )
    do(engine, "UPDATE books SET title = 'Unknown' WHERE title = ''")
    outside_a_transaction(
        engine, "ALTER TABLE books VALIDATE CONSTRAINT title_is_there"
    )
```

`test_my_rule.py`:

```python
import pytest
from sqlalchemy import Engine, text
from sqlalchemy.exc import IntegrityError

from lessons.lesson_41_indexes.library import do
from lessons.lesson_43_safe_changes.library import fill
from lessons.lesson_43_safe_changes.my_rule import add_title_rule


def test_no_empty_titles(postgres: Engine) -> None:
    fill(postgres, books=1_000)
    do(postgres, "UPDATE books SET title = '' WHERE id <= 3")
    add_title_rule(postgres)
    with postgres.connect() as connection:
        unknown = "SELECT count(*) FROM books WHERE title = 'Unknown'"
        assert connection.scalar(text(unknown)) == 3
    with pytest.raises(IntegrityError):
        do(postgres, "INSERT INTO books (title, copies) VALUES ('', 1)")
```

If you repaired first, somebody could add a new empty title before the rule is there. Then `VALIDATE` would fail. With the rule first, no new mistakes can come in. So you repair only a fixed number of old ones.

With many empty titles, step 2 needs batches too.

One warning: until step 2 is done, **every** change of a book with an empty title is refused, even lending it. So repair quickly. Or repair once before the rule, and once after it.

## Quiz

1. It must wait for its lock, and all others queue up behind it.
2. The same value for all is written down once. A random one is different for each row, so the whole table is written again.
3. It does not work inside a transaction, and it can leave a broken index behind.
4. The locks end, others get their turn, and after a crash only one batch is lost.
5. First add the new thing, then move the data and the code, and only then remove the old thing.
