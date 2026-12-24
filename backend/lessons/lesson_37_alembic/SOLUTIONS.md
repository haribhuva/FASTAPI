# Lesson 37: Solutions

## Easy

1. Right.
2. **Repair it.** Alembic suggests a new column `writer`, and removes `author`. With old books, this fails. If you allow empty values, the authors are lost. Use `op.alter_column("books", "author", new_column_name="writer")`.
3. Right. Old books get an empty year.
4. **Repair it.** Old books need a value, so it fails. Add a `server_default`, or fill the column in steps, as in the medium exercise. Is there an honest value for an unknown year? Perhaps the column should be allowed to be empty.
5. **Write it yourself.** Alembic does not see it: `op.create_check_constraint("name_of_the_rule", "books", "pages <= 20000")`.

## Medium

`my_split.py`:

```python
import sqlalchemy as sa
from sqlalchemy import Engine

from lessons.lesson_37_alembic.library import migration


def split_names(engine: Engine) -> None:
    with migration(engine) as op:
        op.add_column("members", sa.Column("first_name", sa.String()))
        op.add_column("members", sa.Column("last_name", sa.String()))
        op.execute(
            "UPDATE members SET first_name = split_part(name, ' ', 1),"
            " last_name = split_part(name, ' ', 2)"
        )
        op.alter_column("members", "first_name", nullable=False)
        op.alter_column("members", "last_name", nullable=False)
        op.drop_column("members", "name")
```

`test_my_split.py`:

```python
from sqlalchemy import Engine, text

from lessons.lesson_37_alembic.my_split import split_names


def test_names_are_split(postgres: Engine) -> None:
    with postgres.begin() as connection:
        connection.execute(text("CREATE TABLE members (id integer, name varchar)"))
        people = "INSERT INTO members VALUES (1, 'Asha Rao'), (2, 'Ravi Kumar')"
        connection.execute(text(people))
    split_names(postgres)
    with postgres.connect() as connection:
        question = "SELECT id, first_name, last_name FROM members ORDER BY id"
        found = [tuple(row) for row in connection.execute(text(question))]
    assert found == [(1, "Asha", "Rao"), (2, "Ravi", "Kumar")]
```

A member with one name gets an empty text as last name. "Maria del Carmen" becomes "Maria" and "del", and "Carmen" is **lost**. So look at the real data before you remove the old column. And ask whether the change is a good idea at all: many people do not have exactly two names.

## Hard

Step 3: `test_migrations_and_models_agree` fails. It shows `add_column` for `language`, because the models know a column that no migration makes.

Step 5: it should contain `op.add_column("books", sa.Column("language", sa.String(length=30), server_default="unknown", nullable=False))`, and `op.drop_column` in `downgrade`. That is right.

Why `downgrade` first? The way back is written **in the file**. Without it, the database says "I am at step X", and nobody knows a step X any more. Then Alembic stops with `Can't locate revision`.

## Quiz

1. It only makes tables that are missing. It does not compare the columns.
2. The table `alembic_version` holds the number of the last step. All steps after it in the chain are missing.
3. Alembic sees one column less and one more. Its suggestion throws the old column away. If it runs, the old data is gone.
4. Their databases have passed this number, so they will not run it again. Then your tables and theirs are different.
5. The column, but not its data.
