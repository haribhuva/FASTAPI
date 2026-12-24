# Lesson 29: Exercises

## Easy: name the state

In which state is `book` after each line? Write down your answers first.

```python
book = Book(title="Kim", author="Rudyard Kipling")  # 1
session.add(book)  # 2
session.commit()  # 3
session.close()  # 4
```

Then check them. Save this as `my_states.py` in this folder, and print the state after each step with `print(state(book))`:

```python
import tempfile

from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Book
from lessons.lesson_29_identity.library import open_library, state

with tempfile.TemporaryDirectory() as folder:
    engine = open_library(folder)
    session = Session(engine)
    # your lines
    engine.dispose()
```

```bash
uv run python -m lessons.lesson_29_identity.my_states
```

## Medium: how many commands?

Guess first: how many `UPDATE` commands does each part send at its commit?

- **A:** Get book 1 and book 2. Change the copies of both.
- **B:** Get book 1. Set the copies to 9, and then back to the old value.
- **C:** Get book 1 into `first` and again into `second`. Change `first.copies`, and then `second.author`.

A hint for A: if several rows need the same `UPDATE`, SQLAlchemy can send the command once, with several sets of values. Our list then shows it once.

Then write `my_commands.py` and count them. `commands = listen(engine)` gives you a list of all commands, with the `SELECT`s too. So count only those for which `command.startswith("UPDATE")` is true. Call `commands.clear()` before each part, and use a new Session for each part.

## Hard: the old value

A librarian's program keeps one Session open for a long time, without a commit. In `test_my_old_value.py`, write two tests:

1. `test_the_old_value_stays`: a first Session reads book 2. A second Session changes its copies to 0. The first one asks again with a `select`, and still sees 2.
2. `test_populate_existing_reads_again`: the same, but the question has `execution_options(populate_existing=True)`. Now the first Session sees 0.

pytest's `tmp_path` works as the folder for `open_library`. Keep the book of the first Session in a variable. Otherwise, it may leave the desk (section 2).

```bash
uv run pytest lessons/lesson_29_identity/test_my_old_value.py
```

Then try this: in the second test, change the copies in the first Session yourself, just before you ask again. What do you see? Lesson 30 explains why.

## Quiz

1. What does the identity map promise?
2. Why does a `select` not overwrite an object that is already on the desk?
3. You change a detached object. What happens?
4. When does `get` ask the database, and when not?
5. Why should you pass a book's number to another job, and not the object?
