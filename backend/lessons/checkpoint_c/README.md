# Checkpoint C: reserve a book

You have finished lessons 25 to 48. First answer the review quiz in the [roadmap](../../ROADMAP.md). Then build this feature yourself, in the real Smart Library.

There is no solution in this folder, on purpose. Try first. Then ask for a review of your work.

## The task

All copies of a book are lent. A member wants to stand in line for it. (You need not check the copies.) Write `app/reservations.py`, with its table in `app/models.py`, and your own migration.

| Request | What it does | Good answer | If it fails |
|---|---|---|---|
| `POST /reservations` with `book_id` and `member_id` | Reserve a book | 201 and the reservation | 404 if the book or the member is missing, 409 if this member has an active reservation for this book |
| `GET /reservations?book_id=7` | The active reservations for this book, the oldest first. `book_id` is required | 200 and a list, with a limit. An unknown book gives an empty list | 422 for a bad number |
| `DELETE /reservations/{reservation_id}` | Give up a reservation | 204 | 404 if it is missing |

The rules:

- A reservation is **active**, or it has ended. Giving up does not delete the row: the library wants to keep the history.
- Giving up twice does no harm. Both answers are 204.
- After giving up, the member may reserve the same book again.
- **A member never has two active reservations for one book. This must be true even if two requests arrive at the same moment.**
- A reservation shows its `id`, `book_id`, `member_id`, and when it was made.

## Think before you write

Write one or two sentences for each, as a comment in your code:

1. Your app could first look, and then add. Why is that not enough? (lesson 39)
2. Which rule in the **database** can promise it? A member may have ten ended reservations for a book, but only one active. (Hint: a partial index can be unique, too: lesson 42.)
3. What happens to the reservations of a book when somebody deletes the book? Choose, and give a reason. If you refuse, look which error `DELETE /books/{book_id}` gives now. Is it still true? (lesson 32)
4. Which questions does the app ask? Which index does each one need? (lesson 41)

## Where to look again

| For | Lesson |
|---|---|
| Turning an `IntegrityError` into a 409 | 31 |
| Loading other objects without N+1 | 33 |
| Migrations | 37 |
| Two requests at the same moment, and `Barrier` | 39 |
| Partial indexes | 42 |
| Limits and pages | 44 |

Four hints about tools:

- The tests of the app run on SQLite and on PostgreSQL. For a partial index in a model, give the condition twice: `postgresql_where=...` and `sqlite_where=...`.
- `uv run alembic check` compares your models with the database. It says whether a migration is still missing.
- Read the migration that Alembic writes for you, line by line. If you find `sa.text('now()')`, change it to `sa.func.now()`, as in migration 0002. SQLite does not know `now()`. Then test it in both directions: `upgrade` and `downgrade`.

## The tests

Write `app/test_reservations.py`. The fixtures `client` and `new_session` are in `app/conftest.py`, and `app/test_races.py` shows how to test two visitors at once.

Test at least:

1. reserving a book, and finding it in the line
2. a second reservation of the same member: 409
3. two **different** members for one book: both are fine
4. giving up, and reserving again
5. a book that does not exist
6. **ten requests of the same member at the same moment: exactly one 201, and nine 409.** Call your function directly, and connect before the `Barrier`, as in `app/test_races.py`. With `client`, the requests often come one after another, and the test is green by luck
7. your **migration**: run `upgrade(engine)` on an empty database. Then reserve, give up, and reserve again. The other tests build their tables from the models. So they do not notice a mistake in your migration, and neither does Alembic if the condition of an index is missing

```bash
uv run pytest app
TEST_ON=postgres uv run pytest app/test_reservations.py
```

## You are done when

- [ ] all tests pass on SQLite **and** on PostgreSQL
- [ ] test 6 turns red when you remove the rule from the **model**, and only look before you add
- [ ] `alembic upgrade head`, `alembic downgrade -1` and `alembic upgrade head` work one after another
- [ ] `alembic check` finds nothing to do
- [ ] you can explain every line to a friend
