# Lesson 36: Exercises

## Easy: does it survive?

1. Start the database. Run `uv run alembic upgrade head`, which makes the tables, and then `uv run python -m app.add_examples`.
2. Run `docker compose down`, and then `docker compose up --detach --wait`.
3. Run `add_examples` again. What does it say, and why?

Before you try, answer: what would happen with `docker compose down --volumes` in step 2?

## Medium: more strange commands

In `my_commands.py` in this folder, send these commands to SQLite **and** to PostgreSQL. Use `attempt`, `fill` and `open_sqlite` from [library.py](library.py), as [step2_breaks.py](step2_breaks.py) does. Print the results side by side.

1. `SELECT count(*) FROM books WHERE title = "Emma"` (double quotes)
2. `INSERT INTO books VALUES (1, 'Kim', 1)` (the number 1 is taken)
3. `SELECT title FROM books ORDER BY copies LIMIT 1`

Which ones differ? What do double quotes mean in PostgreSQL?

## Hard: who waits for whom?

In step 3, Ravi changed **another** book than Asha. What happens if both change Emma?

In `test_my_wait.py`, write a test with the fixture `postgres` (from `lessons/conftest.py`; pytest finds it by itself). Give Ravi's Session this command first, so that the test cannot wait forever. After half a second of waiting, PostgreSQL then answers with an `OperationalError`. Do not commit after this command:

```python
ravi.execute(text("SET lock_timeout = '500ms'"))
```

Then show both: Ravi fails while Asha has not finished, and Ravi succeeds after `asha.commit()`. (After an error, Ravi needs a `rollback()`.)

```bash
uv run pytest lessons/lesson_36_postgres/test_my_wait.py
```

## Quiz

1. What is the difference between an image, a container and a volume?
2. Why do we write `127.0.0.1:` before the port?
3. Why did two librarians disturb each other in SQLite, but not in PostgreSQL?
4. Name two mistakes that SQLite lets pass.
5. You change the password in `.env`, and now nobody can log in. Why?
