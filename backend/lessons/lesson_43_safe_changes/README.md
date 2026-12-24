# Lesson 43: Safe changes on a large live table

After this lesson you can change a table with hundreds of thousands of rows while the library stays open.

> All numbers come from real runs with PostgreSQL 16.16, installed directly on a computer, without Docker.

## 1. The problem

Your migration ran perfectly on your own computer. On Monday morning, you run it on the real server. For four seconds, no page answers. A thousand visitors press "reload". Now there are a thousand more questions. The library is down, and your command was right.

## 2. First principles

You know locks on **rows** from lesson 39. There are also locks on the **whole table**. Each command takes one, and some do not get along with others:

| Command | Others may read | Others may write |
|---|---|---|
| `SELECT` | yes | yes |
| `UPDATE`, `INSERT` | yes | yes (other rows) |
| `CREATE INDEX` | yes | **no** |
| `CREATE INDEX CONCURRENTLY` | yes | yes |
| Most forms of `ALTER TABLE` | **no** | **no** |

So two questions decide everything:

1. **How strong is the lock?** The table above says it.
2. **How long is it held?** Until the end of the transaction. A strong lock for 5 thousandths of a second hurts nobody. A strong lock for 5 seconds is a disaster.

And there is a trap: **locks have a queue.** If your `ALTER TABLE` must wait for somebody, all who come later must wait **behind** it, even if they only want to read.

```mermaid
flowchart LR
    R["a long report is reading"] --> A["ALTER TABLE waits"]
    A --> V1["visitor waits"]
    A --> V2["visitor waits"]
```

**In the library:** you want to change the sign on the door. That takes a second. But you must wait until the slow visitor in the doorway has gone. While you stand there with the ladder, nobody else gets in.

**Where this picture stops being accurate:** visitors could walk around your ladder. In the database, the queue is strict.

## 3. Make it work

Good news first. This is from [step1_works.py](step1_works.py), on a table with 400,000 books:

```sql
ALTER TABLE books ADD COLUMN language text NOT NULL DEFAULT 'unknown'
```

```bash
uv run python -m lessons.lesson_43_safe_changes.step1_works
```

```text
new column: 8 ms
```

PostgreSQL did not touch the 400,000 rows. It wrote down once: "whoever has no language has `unknown`."

## 4. Make it break

[step2_breaks.py](step2_breaks.py) has two visitors. One reads a book, the other one writes, and both do it all the time. We remember the **longest** wait of each. Meanwhile, we run a change.

```bash
uv run python -m lessons.lesson_43_safe_changes.step2_breaks
```

```text
index    2.81 s in all
index    longest wait to read    0.01 s
index    longest wait to write   2.77 s
rewrite  4.23 s in all
rewrite  longest wait to read    4.17 s
rewrite  longest wait to write   4.17 s
a reader behind a waiting change: 1.51 s
```

1. **`CREATE INDEX`** let the reader go on, but nobody could write for almost three seconds.
2. **"rewrite"** adds a card number: `DEFAULT gen_random_uuid()::text`. (`gen_random_uuid` makes a random text, and `::text` turns it into the type `text`.) Now each row needs **another** value, so the trick from step 1 does not work. PostgreSQL writes the whole table again. For more than four seconds, everything stands still.
3. **The queue:** a report was reading. A tiny change had to wait for it. And a visitor who only wanted to read waited too, for 1.51 seconds.

With 40 million rows, seconds become minutes.

## 5. Make it right

From [step3_better.py](step3_better.py).

### An index without a break

```sql
CREATE INDEX CONCURRENTLY on_title ON books (title)
```

It reads the table twice, and writes down what changes in the meantime. It also waits until older transactions have ended. Two things are special:

- It does not work inside a transaction.
- If it fails, it leaves a **broken index** behind, marked as `INVALID`. Remove it with `DROP INDEX CONCURRENTLY`, and begin again. (A plain `DROP INDEX` needs a strong lock.)

### Ask politely for the lock

```python
connection.execute(text("SET LOCAL lock_timeout = '100ms'"))
connection.execute(text(change))
```

`lock_timeout` says: "I wait at most this long for a lock." If it is not free, we step back, let the visitors pass, and try again a little later. `SET LOCAL` counts only until the end of this transaction.

### A required column, in small steps

`add_card_numbers` does the work of the terrible "rewrite" in seven small steps:

| Step | What happens | Lock |
|---|---|---|
| 1 | Add an **empty** column | strong, but only for a moment |
| 2 | From now on, new books get a number | strong, for a moment |
| 3 | Fill the old books, 5,000 at a time, with a commit after each | only these rows |
| 4 | Add the rule "not empty" as `NOT VALID`: it counts for new and changed rows | strong, for a moment |
| 5 | `VALIDATE` the rule: check the old rows | weak. Reading and writing go on |
| 6 | `SET NOT NULL`. PostgreSQL sees the rule, and does not check again | strong, for a moment |
| 7 | Remove the rule, since nobody needs it now | strong, for a moment |

The idea is always the same: **long work with a weak lock, and strong locks only for a moment.**

```bash
uv run python -m lessons.lesson_43_safe_changes.step3_better
```

```text
index: 1.7 s in all
   longest wait to read    0.01 s
   longest wait to write   0.03 s
cards: 16.5 s in all
   longest wait to read    0.02 s
   longest wait to write   0.03 s
```

## 6. Make it fast

Not the whole time counts here, but the longest wait of a visitor. 400,000 books. Our computer: 6 cores, 14 GB of memory, Python 3.14.4.

| Change | Way | In all | Longest wait to read | Longest wait to write |
|---|---|---|---|---|
| Index | At once | 2.8 s | 0.01 s | **2.77 s** |
| | `CONCURRENTLY` | 1.7 s | 0.01 s | 0.03 s |
| Card numbers | At once | 4.2 s | **4.17 s** | **4.17 s** |
| | In small steps | **16.5 s** | 0.02 s | 0.03 s |

The small steps are almost four times **slower** in all, but no visitor has to wait long.

The index times change a lot from run to run, so do not compare the 1.7 s with the 2.8 s. And it is not a promise of zero: on a busy computer, a visitor once waited 1.16 s behind `CONCURRENTLY`, and 0.70 s behind the small steps.

## 7. Trade-offs

| Way | What it costs | When not to use it |
|---|---|---|
| Everything at once | The library stands still | On a small table, or at night with a closed door, it is the best way |
| `CONCURRENTLY` | More work, and perhaps a broken index to clean up | Inside a normal migration, without a special block |
| Small steps | More time, more code, several migrations | On tables with some thousand rows |

### Code and tables do not change at the same moment

While you put a new version on the server, the old one is still running for a while. If you rename a column, the old code breaks. So big changes are made in three rounds:

1. **Expand:** add the new column. The old code does not notice.
2. **Move:** the new code writes both, and the old rows are copied.
3. **Contract:** when nobody uses the old column any more, remove it, in a later migration.

## What changed in the Smart Library

[migrations/env.py](../../migrations/env.py) sets `lock_timeout = '3s'`. If a migration cannot get its lock within three seconds, it stops. A normal migration has changed nothing then, and you can try again later. `transaction_per_migration=True` gives each step its own commit. So the strong lock of one step does not last through all the others. Without this, one waiting migration could block all visitors.

For an index on a large table, a migration would look like this:

```python
def upgrade() -> None:
    with op.get_context().autocommit_block():
        op.execute("SET lock_timeout = 0")
        op.create_index(
            "ix_books_author", "books", ["author"], postgresql_concurrently=True
        )
        op.execute("SET lock_timeout = '3s'")
```

`autocommit_block` leaves the transaction for this command. Here the time limit is switched off: a waiting `CONCURRENTLY` blocks nobody, and with a limit it would leave a broken index. (We did not run this example as a migration.) The batches of step 3 do not belong into a migration at all, because they commit. Run them as a program of their own. Our own three indexes from lesson 41 were made in the simple way. The tables are still small.

## Remember

- Ask two things: how strong is the lock, and how long is it held?
- A waiting change blocks everybody behind it. Set a `lock_timeout`.
- `CREATE INDEX CONCURRENTLY` on every large table.
- Long work in batches, with a commit after each.
- Expand, move, contract.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [PostgreSQL: ALTER TABLE](https://www.postgresql.org/docs/16/sql-altertable.html), section "Notes": about defaults, `NOT VALID`, `VALIDATE` and `SET NOT NULL`
- [PostgreSQL: CREATE INDEX](https://www.postgresql.org/docs/16/sql-createindex.html), "Building Indexes Concurrently"
- [PostgreSQL: Explicit Locking](https://www.postgresql.org/docs/16/explicit-locking.html), with the full table of locks
- [Alembic: `autocommit_block`](https://alembic.sqlalchemy.org/en/latest/api/runtime.html), and `reference/sqlalchemy/doc/build/dialects/postgresql.rst` about `postgresql_concurrently`
- [test_lesson.py](test_lesson.py) checks the claims. The numbers come from real runs of the step files.
