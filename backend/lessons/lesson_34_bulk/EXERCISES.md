# Lesson 34: Exercises

## Easy: objects or one command?

1. Correct the title of one book
2. All books with 0 copies get the author "unknown"
3. Each member gets a letter, and then the note "letter sent"
4. Delete all loans that are older than ten years

## Medium: a new name

An author has a new name. In `my_rename.py` in this folder, write `rename_author(session, old, new) -> int`. It uses one `update`, commits, and returns the number of changed books.

In `test_my_rename.py`, test the number, and test that a book which was on the desk **before** the change knows the new name afterwards. `open_library(tmp_path, 10)` from `lessons.lesson_34_bulk.library` makes a database with ten books, and returns its engine. Open a `Session(engine)` on it, and call `engine.dispose()` at the end. Every second one is by Jane Austen, beginning with book 1.

```bash
uv run pytest lessons/lesson_34_bulk/test_my_rename.py
```

Then answer: your test would pass with `synchronize_session=False` too. Why? (What does a commit do with the objects?)

## Hard: the trap

In `test_my_trap.py`, show the trap of `"evaluate"` from section 5:

1. A first Session reads book 2, which has 1 copy. Keep it in a variable.
2. A second Session sets its copies to 50, and commits.
3. The first Session runs "every book with more than 10 copies gets 7", with the mode `"evaluate"`.
4. Compare the object with the table. `select(Book.copies).where(Book.id == 2)` shows the table.

Then do the same with `"fetch"`. Use `@pytest.mark.parametrize` for both modes.

Expect 1 in the object with `"evaluate"`, and 7 with `"fetch"`. The table says 7 both times.

```bash
uv run pytest lessons/lesson_34_bulk/test_my_trap.py
```

## Quiz

1. What is a stale object?
2. What does `synchronize_session=False` do?
3. Why can `"evaluate"` miss a changed row, and `"fetch"` not?
4. Why is a bulk change in a fresh Session so quick?
5. Does `delete(Book)` follow the `cascade` of a relationship?
