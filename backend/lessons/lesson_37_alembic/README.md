# Lesson 37: Alembic migrations

After this lesson you can change the tables of a running library, without losing a single book.

> The outputs come from real runs with PostgreSQL 16.16, installed directly on a computer. With PostgreSQL in Docker (lesson 36), they should be the same.

## 1. The problem

Your library has 10,000 books. Now each book needs a language. You add one line to the class `Book`, and start the app. Every page answers with an error: the column does not exist.

`create_all` does not help. It makes tables that are **missing**. It never changes a table that is there.

You could delete the database and begin again. With 10,000 real books, you cannot.

## 2. First principles

The code and the tables must fit together. When you change the code, somebody must change the tables, on **every** computer: yours, your colleague's, and the server's. They all start from a different place.

So we write each change down as one small step, with a number. Each database remembers which step it has reached. Then a program can work out what is still missing.

- Such a step is called a **migration** (or revision).
- **Alembic** is the program that runs them. It comes from the makers of SQLAlchemy.
- The database remembers its number in a small table, `alembic_version`.

```mermaid
flowchart LR
    E["empty"] -->|"0001: first tables"| A["revision 0001"]
    A -->|"0002: next change"| B["revision 0002"]
    B -->|"downgrade"| A
```

**In the library:** the shelves are rebuilt after a numbered plan. In each branch, a card on the wall says "we have finished step 7". So every branch knows where to go on.

**Where this picture stops being accurate:** a branch can look at its shelves. Alembic believes only the card. If somebody changes a table by hand, Alembic does not know.

## 3. Make it work

The app has a folder [migrations/](../../migrations/) now:

| File | What it is |
|---|---|
| `alembic.ini` | Where the folder is, and how much Alembic tells you |
| `migrations/env.py` | Which database, and which models. It takes the address from `.env` |
| `migrations/script.py.mako` | The empty form for a new migration |
| `migrations/versions/` | The migrations themselves |

In a new project, `uv run alembic init migrations` makes these files, and you adjust them.

The first migration was written by Alembic itself:

```bash
uv run alembic revision --autogenerate -m "first tables" --rev-id 0001
```

(Do not run this now. It has been done. `--rev-id` chooses the number. Without it, Alembic invents one, such as `4f1f1631861b`. The order comes from `down_revision`, not from the number.) **`--autogenerate`** compares the models with the database. The database was empty, so Alembic wrote down everything. From [0001_first_tables.py](../../migrations/versions/0001_first_tables.py):

```python
def upgrade() -> None:
    op.create_table(
        "books",
        sa.Column("id", sa.Integer(), nullable=False),
        ...


def downgrade() -> None:
    op.drop_table("reviews")
    ...
```

- `upgrade` goes one step forward, and `downgrade` one step back.
- `down_revision` at the top says which step comes before. So the steps form a chain.

[step1_works.py](step1_works.py) runs it on a practice database:

```bash
uv run python -m lessons.lesson_37_alembic.step1_works
```

```text
at the start: []
after 0001:   ['alembic_version', 'books', 'loans', 'members', 'reviews']
revision:     0001
all the way back: ['alembic_version'] None
```

These are the commands that you need every day:

| Command | What it does |
|---|---|
| `uv run alembic upgrade head` | Run all missing steps. `head` means the newest one |
| `uv run alembic current` | Where is this database? |
| `uv run alembic history` | Show all steps |
| `uv run alembic downgrade -1` | One step back. **Do not try it now.** From 0001, it deletes all tables and all books |
| `uv run alembic revision --autogenerate -m "what changes"` | Write a new step |

## 4. Make it break

[step2_breaks.py](step2_breaks.py) begins with an old table. It has two books, and the title is in a column called `name`. In the model of today, it is called `title`.

```bash
uv run python -m lessons.lesson_37_alembic.step2_breaks
```

```text
1. create_all: ['id', 'name']
2. new column: column "language" of relation "books" contains null values
3. Alembic suggests: ['add_column title', 'remove_column name']
   as suggested: column "title" of relation "books" contains null values
   after a 'repair': [(1, None), (2, None)]
```

1. `create_all` saw a table `books`, and did nothing.
2. A new column must not be empty (`nullable=False`). But what about the two old books? The database refuses. **With an empty table on your own computer, this would have worked.** You would have noticed it only on the real server.
3. This is the worst one. Alembic compares two pictures: before, there was `name`, and now there is `title`. It cannot know that you **renamed** it. So it suggests a new column, and throws the old one away. The new column is required, so with old books this fails first, as in point 2. Now many people "repair" it, and let the column be empty. We did that, and **all titles are gone. There was no error.** (With an empty table, even the first try would have run.)

## 5. Make it right

**Rule: `--autogenerate` writes a suggestion. You read it, line by line, before you run it.** From [step3_better.py](step3_better.py):

```python
op.alter_column("books", "name", new_column_name="title")
```

Say what you mean: a new name, for the same column.

```python
language = sa.Column("language", sa.String(), nullable=False, server_default="unknown")
op.add_column("books", language)
```

`server_default` is a value that the **database** puts in by itself, for the old rows and for new ones.

```bash
uv run python -m lessons.lesson_37_alembic.step3_better
```

```text
differences: []
the books now: [(1, 'Emma'), (2, 'Dune')]
with a language: [(1, 'Emma', 'unknown'), (2, 'Dune', 'unknown')]
the power is gone: ['id', 'title', 'language']
```

The last line shows one more thing. A migration added a column `shelf`, and then crashed. The column is **not** there. In PostgreSQL, a change of a table belongs to the transaction, like any other change. So a migration happens completely, or not at all. (Not every kind of database can do this.)

### What Alembic does not see

- New **names** for tables and columns, as above.
- `CHECK` rules. With our settings, it does not notice if you add or change one. You must write that yourself.

### Names for the rules

A migration can only remove a rule whose name it knows. If we do not choose a name, each kind of database invents its own. So [database.py](../../app/database.py) has a list `NAMES` now, a **naming convention**. The email rule is called `uq_members_email` everywhere.

### Two tests that protect you

[test_migrations.py](../../app/test_migrations.py) runs all migrations, and compares the result with the models. If you change a model and forget the migration, a test turns red. A second test compares the names of the `CHECK` rules.

## 6. Make it fast

This lesson has nothing to measure. Our tables are tiny. On a large table with visitors, a migration can stop the whole library. That is a topic of its own, in lesson 43.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| Migrations | One more file for each change | For a practice database that you throw away, `create_all` is enough |
| `--autogenerate` | You must check it | For moving or repairing data, write the step yourself |
| `downgrade` | If a step removed a column, going back brings the column, but **not its data** | On a real server, make a new step forward, or use a backup |

**Never change a migration that others have run already.** Their databases will not run it again. Write a new one.

## What changed in the Smart Library

The app no longer calls `create_all` when it starts. The tables come from the migrations. So after every change, there is one step before the start:

```bash
uv run alembic upgrade head
uv run python -m app.add_examples
uv run uvicorn app.main:app --reload
```

You did the first line in lesson 36 already. Now you know what it does. If there is nothing new, it changes nothing.

**What if the tables were made by `create_all`?** Then there are tables, but no card on the wall. The first step fails with `relation "books" already exists`. If there are only examples in the database, begin again. **This deletes the course database:**

```bash
docker compose down --volumes
docker compose up --detach --wait
uv run alembic upgrade head
uv run python -m app.add_examples
```

Why does the app not run the migrations by itself? Later, several copies of the app may start at the same moment. Then they would all try to change the same tables.

## Remember

- `create_all` never changes a table that exists.
- One change, one numbered step. The database remembers its number.
- Autogenerate suggests. You read, and you decide.
- A new name looks like "remove and add". That can delete data.
- A new required column needs a value for the old rows.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [Alembic: Auto Generating Migrations](https://alembic.sqlalchemy.org/en/latest/autogenerate.html), about what it sees and what it does not
- [Alembic: The Importance of Naming Constraints](https://alembic.sqlalchemy.org/en/latest/naming.html), and `reference/sqlalchemy/doc/build/core/constraints.rst`
- Alembic 1.20.1. A new version may see more.
- [test_lesson.py](test_lesson.py) and [test_migrations.py](../../app/test_migrations.py) check the claims.
