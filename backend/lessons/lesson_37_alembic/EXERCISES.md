# Lesson 37: Exercises

## Easy: what will Alembic write?

You make these changes to a model, and run `--autogenerate`. Is the suggestion right, or must you repair it?

1. A new table `Shelf`
2. `Book.author` is called `Book.writer` now
3. A new column `Book.year: Mapped[int | None]`
4. A new column `Book.year: Mapped[int]`, and there are 10,000 books
5. A new `CheckConstraint("pages <= 20000", ...)`

## Medium: split a name

In `my_split.py` in this folder, write `split_names(engine)`. The table `members` has the columns `id` and `name`, with entries such as "Asha Rao". Afterwards, it has `id`, `first_name` and `last_name`, and nothing is lost.

You need four steps. Use `migration(engine)` from [library.py](library.py):

1. add two columns that may be empty
2. fill them: `op.execute("UPDATE members SET ...")`
3. forbid empty values: `op.alter_column("members", "first_name", nullable=False)`
4. remove the old column

In PostgreSQL, `split_part(name, ' ', 1)` gives the first word, and `split_part(name, ' ', 2)` the second one.

In `test_my_split.py`, make the old table yourself with `text("CREATE TABLE ...")`, with two members, and check the result. Use the fixture `postgres`.

```bash
uv run pytest lessons/lesson_37_alembic/test_my_split.py
```

Then think: what happens to a member with only one name? And to "Maria del Carmen"?

## Hard: a real step in the app

Do this on your own computer, and take it back at the end.

1. Commit your work first, so that nothing can be lost.
2. Add `language: Mapped[str] = mapped_column(String(30), server_default="unknown")` to `Book` in `app/models.py`.
3. Run `uv run pytest app/test_migrations.py`. Which test fails, and what does it say?
4. Run `uv run alembic upgrade head`, and then `uv run alembic revision --autogenerate -m "book language"`.
5. Read the new file in `migrations/versions/`. Is it right?
6. Run `uv run alembic upgrade head`, and the test again. Look at `uv run alembic current`.
7. Check that `uv run alembic current` shows **your** new step. Only then go back: `uv run alembic downgrade -1`. Then delete **your new** migration file, and remove your line from `app/models.py`.

Why must you run `downgrade` **before** you delete the file?

## Quiz

1. Why does `create_all` not add a new column?
2. How does Alembic know which steps are missing?
3. Why is a renamed column so dangerous with `--autogenerate`?
4. Why should you not change a migration that others have run?
5. A step removed a column. What does `downgrade` bring back?
