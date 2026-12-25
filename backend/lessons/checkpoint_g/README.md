# Checkpoint G: the maintenance drill

You have finished all lessons. First answer the review quiz in the [roadmap](../../ROADMAP.md). Then do this drill. It is the last exercise of the course, and the most useful one.

There is no solution in this folder, on purpose.

## The rule

You may use **only** the [maintenance guide](../../docs/MAINTENANCE.md). Do not ask anybody, and do not search the internet. Imagine that it is 3 in the morning, and that somebody else wrote the guide.

Each time you do not know how to go on, make a mark in the guide. **These marks are the result of the drill.** The restored library is only a by-product.

## Before you begin

- Never practise with real data. Use the library on your own computer, with the example books and some members and reviews that you have invented.
- At home, some commands are different. The guide is written for the server:

| In the guide | At home |
|---|---|
| `export COMPOSE_FILE=...` | Leave it out. Then only the database and Redis run in Docker |
| `docker compose stop app worker` | Ctrl+C in the windows of the app and the worker |
| `docker compose run --rm migrate` | `uv run alembic upgrade head` |
| `docker compose start app worker` | Start both as in [app/README.md](../../app/README.md) |

- You have no Docker, but PostgreSQL is on your computer? `docker compose exec database` only means "in the box of the database". So leave these words out, and add the address of **your practice** database, for example `psql -h 127.0.0.1 -p 5433 -U library`. For the backup, use the `pg_dump` line of `deploy/backup.sh`, and for the restore the `createdb` and `pg_restore` lines of `deploy/restore.sh`. Look twice at the number of the port. Say in your notes that you did it this way.
- Take a clock. Write down when you begin and when you end each task.

## Task 1: the library is gone

1. Write down how many books, members and reviews there are.
2. Make a backup.
3. Add one more review. It comes **after** the backup.
4. Now the accident: in your **practice** database, delete all reviews. Look at the address in `.env` twice before you press Enter.
5. Repair it, with part 4 of the guide.

Afterwards, answer in your notes:

- How long was the library closed?
- What is missing now, and who would notice it?
- Would it have been better to bring back only the reviews? How?

## Task 2: one new package

1. Find a package that has a newer version. Choose a small one, and not FastAPI.
2. Read what has changed.
3. Update it, with part 5 of the guide. All tests must be green, on SQLite and on PostgreSQL.
4. Now pretend that it is bad, and go back. Are `pyproject.toml` and `uv.lock` exactly as before? `git diff THE-COMMIT-BEFORE -- pyproject.toml uv.lock` must show nothing. Then `uv sync`, and the tests once more.

## Task 3: it is slow tonight

Ask a friend to break something, without telling you what. If you have no friend for this, write six problems on pieces of paper, mix them, wait a day, and draw one. For example:

- Redis is stopped.
- The worker is stopped, and there are 50 jobs.
- A window with `psql` has begun a transaction with `BEGIN; LOCK TABLE books;`, and somebody has gone to lunch.
- The index `ix_books_title_parts` is deleted, and there are 100,000 books. ([Lesson 100](../lesson_100_load_test/README.md) shows how to fill them.)

Find it with part 7 of the guide. Which line of the table led you there? If none did, write a new one.

## Task 4: repair the guide

For each mark, change the guide, so that you would not have stopped there. Then let somebody else read it who has not taken this course. Where they stop, it is not finished.

## Write down, in one or two sentences each

1. How much data can you lose at most, and is that all right for the members?
2. What can only you do? What happens if you are ill?
3. Which step frightened you? Make it smaller, or practise it once more.
4. When is the next drill? Put it into your calendar.

## You are done when

- [ ] a backup became a working library again, and you saw the right numbers
- [ ] you know how many minutes this takes
- [ ] a package is updated, and you have also gone back once
- [ ] you have found one fault with the help of the guide
- [ ] the guide has at least three improvements from you
- [ ] the date of the next drill is in your calendar

Then you are finished with the course. You can now build an app, protect it, measure it, run it and repair it. And you know what it can do, because you have looked, and not because somebody told you.
