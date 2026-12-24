# Lesson 42: Partial and covering indexes, and when indexes hurt

After this lesson you can build an index that is 60 times smaller, and you can say no to indexes that nobody needs.

> All numbers come from real runs with PostgreSQL 16.16, installed directly on a computer, without Docker.

## 1. The problem

After the last lesson, you love indexes. So you make one for each column, "just in case". Reading is quick now. But lending a book has become slow. The disk is full too.

And one more thing. The library has half a million loans, but only 5,000 books are out at the moment. Every morning, you look for the late ones among these. Why should the index hold the other 495,000?

## 2. First principles

An index is a **second place** where the same facts stand. That has two results:

1. **Everything that is written twice must be changed twice.** A new loan is one row in the table, and one entry in **every** index.
2. **You may choose what stands there.** Nobody says that the catalogue must list every book, or only the author.

From the second point come two special kinds:

- A **partial index** holds only some of the rows: those that fit a condition.
- A **covering index** holds more columns, so that it has the whole answer. Then the table is not needed at all.

**In the library:** a partial index is a small box with cards for the lent books only. A covering index is a card that also shows the number of pages. If you only want to know that, you do not walk to the shelf.

**Where this picture stops being accurate:** a card can be out of date. An index never is. The database keeps it right with every change, and that is exactly what costs time.

## 3. Make it work

From [step1_works.py](step1_works.py):

```sql
CREATE INDEX all_loans ON loans (due_on)

CREATE INDEX open_loans ON loans (due_on) WHERE returned_on IS NULL
```

The `WHERE` makes it partial.

```bash
uv run python -m lessons.lesson_42_special_indexes.step1_works
```

```text
all_loans    3.20 MB
open_loans   0.05 MB
open_loans is used: True
```

PostgreSQL had both, and took the small one.

**The condition must stand in your question too.** Without `returned_on IS NULL` in the question, the database cannot use this index. The other loans are missing there, so the answer could be wrong.

A partial index can also be a **rule**. "Each member has at most one valid card. Old cards do not matter":

```sql
CREATE UNIQUE INDEX one_valid_card ON cards (member_id) WHERE valid
```

An ordinary `UNIQUE` would forbid old cards as well. In SQLAlchemy, you write it in the model:

```python
Index("one_valid_card", "member_id", unique=True, postgresql_where=text("valid"))
```

## 4. Make it break

[step2_breaks.py](step2_breaks.py) follows the advice "more is better". It adds 50,000 loans to a table with 200,000.

```bash
uv run python -m lessons.lesson_42_special_indexes.step2_breaks
```

```text
0 extra indexes   0.52 s,   0.0 MB of indexes
2 extra indexes   1.20 s,   3.9 MB of indexes
8 extra indexes   3.54 s,  18.9 MB of indexes
```

With eight indexes, writing takes **nearly seven times** as long. And nobody notices the reason, because no command looks wrong.

## 5. Make it right

**First: find the useless ones.** PostgreSQL counts how often each index is used. From [step3_better.py](step3_better.py):

```sql
SELECT indexrelname FROM pg_stat_user_indexes AS used
JOIN pg_index USING (indexrelid)
WHERE idx_scan = 0 AND NOT indisunique ORDER BY indexrelname
```

`idx_scan` counts the uses. `JOIN ... USING (indexrelid)` joins the rows with the same `indexrelid`. `indisunique` is true for a unique index. We leave these out: they are rules, and they work even if nobody searches with them.

**Second: make the good ones better.**

```sql
CREATE INDEX covering ON loans (member_id) INCLUDE (book_id, due_on)
```

It is sorted by `member_id` only. `INCLUDE` puts two more values next to it. They travel along, and cannot be used for searching.

```bash
uv run python -m lessons.lesson_42_special_indexes.step3_better
```

```text
plain:    Bitmap Heap Scan < Bitmap Index Scan
covering: Index Only Scan
Heap Fetches: 0
never used: ['just_in_case']
```

**`Index Only Scan`** means: the index alone was enough. "Heap" is PostgreSQL's word for the table. `Heap Fetches: 0` says that it never had to look there.

This is not always 0. An index does not know whether a **new** row may be seen by you already (lesson 38). So for pages with fresh changes, PostgreSQL looks into the table. A cleaning job, called `VACUUM`, marks the quiet pages. The server runs it by itself from time to time. So a covering index helps most when the table changes rarely.

## 6. Make it fast

```bash
uv run python -m lessons.lesson_42_special_indexes.measure
```

500,000 loans, the middle of 15 runs. Our computer: 6 cores, 14 GB of memory, Python 3.14.4. The table itself has 24.88 MB.

| Question | Index | Time | Size |
|---|---|---|---|
| Open loans of three months | none | 115.92 ms | |
| | all loans | 7.11 ms | 3.20 MB |
| | **partial** | **1.78 ms** | **0.05 MB** |
| Ten loans of one member | none | 110.64 ms | |
| | plain | 1.06 ms | 4.53 MB |
| | covering | 0.98 ms | 15.06 MB |
| 25,000 loans of one school | none | 127.12 ms | |
| | plain | 24.04 ms | 4.53 MB |
| | **covering** | **11.10 ms** | 15.06 MB |

- The partial index wins everywhere: quicker **and** 60 times smaller.
- **For ten loans, the covering index is useless.** It is three times as large, and the time is nearly the same. In a second run, it was 1.02 against 1.04 ms.
- For 25,000 loans (`SELECT min(due_on) ... WHERE member_id BETWEEN 1 AND 2500`), it needs less than half the time, because PostgreSQL does not have to jump through the whole table.

So "covering" is not a medal. It helps if a question touches **many** rows and needs **few** columns.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| Any index | Each write takes longer, and it needs space | If you cannot name the slow question |
| Partial | The question must contain the condition | If most rows fit the condition |
| Covering | Much larger | If a question returns only a few rows |

Before you remove an index with `idx_scan = 0`, ask two things. Since when does the server count? And does a yearly report need it?

## What changed in the Smart Library

Nothing. Our table `loans` holds only open loans, because a returned loan is deleted. So it is small already. And our three new indexes from the last lesson each have a reason.

## Remember

- Every index makes writing slower.
- First the slow question, then the index.
- Partial: only the rows that you ask for. It can also be a rule.
- Covering: the whole answer is in the index. It pays off for many rows.
- PostgreSQL counts the uses. Remove what nobody needs.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [PostgreSQL: Partial Indexes](https://www.postgresql.org/docs/16/indexes-partial.html)
- [PostgreSQL: Index-Only Scans and Covering Indexes](https://www.postgresql.org/docs/16/indexes-index-only-scans.html)
- `reference/sqlalchemy/doc/build/dialects/postgresql.rst`, about `postgresql_where` and `postgresql_include`
- The numbers come from real runs of [step2_breaks.py](step2_breaks.py) and [measure.py](measure.py). A second run of the first one gave 0.49, 1.19 and 3.62 s.
- [test_lesson.py](test_lesson.py) checks the claims.
