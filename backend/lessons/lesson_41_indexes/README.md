# Lesson 41: Indexes and EXPLAIN ANALYZE

After this lesson you can find out why a question is slow, and make it many times faster.

> All reports and numbers come from real runs with PostgreSQL 16.16, installed directly on a computer, without Docker.

## 1. The problem

The library is ten years old, and has half a million old loans. A member asks: "which books did I borrow?" The page needs a moment. Then a hundred members ask at the same time, and the whole library is slow.

On your own computer, with 20 loans, you never noticed.

## 2. First principles

A table is a heap of rows, in no special order. To find the loans of member 4711, the database has only one way: look at **every** row. Half a million rows, for ten hits.

You know the solution from every library: the **card catalogue**. The books stand on the shelves as they like. But the cards are **sorted** by author. In something sorted, you do not search from the beginning. You open it in the middle, and know at once: further to the left, or to the right. With each step, half of it is gone. For a million cards, 20 steps are enough.

Such a catalogue for a table is called an **index**. It holds the sorted values of a column, and for each value the place of the row.

```mermaid
flowchart LR
    Q["member 4711?"] --> I["index: sorted by member"]
    I -->|"10 places"| T[("table: 500,000 rows")]
```

**Where this picture stops being accurate:** nobody searches card by card. The index is a tree of pages. Each page leads to hundreds of others. So three or four pages are enough, even for millions of rows. PostgreSQL calls this kind a **B-tree**.

You have used an index already. The primary key has one, and so has each `UNIQUE` rule.

## 3. Make it work

How do you see what the database does? You ask it. **`EXPLAIN ANALYZE`** in front of a question runs it, and gives back a report instead of the rows. [step1_works.py](step1_works.py) asks for one loan by its number:

```bash
uv run python -m lessons.lesson_41_indexes.step1_works
```

```text
Index Scan using old_loans_pkey on old_loans  (cost=0.42..8.44 rows=1 width=27) (actual time=0.015..0.017 rows=1 loops=1)
  Index Cond: (id = 4711)
  Buffers: shared hit=4
Planning:
  Buffers: shared hit=29
Planning Time: 0.335 ms
Execution Time: 0.042 ms
```

Do not be afraid of it. Read only these parts at first:

| Part | What it says |
|---|---|
| `Index Scan using old_loans_pkey` | The way: through the index of the primary key |
| `rows=1` in the first bracket | What PostgreSQL **expected** |
| `rows=1` after `actual` | What it really **found** |
| `Buffers: shared hit=4` | It looked at 4 pages. A page has 8 kB. This is the real work |
| `Execution Time` | How long it took, inside the database |

The `cost` is not a time. It is PostgreSQL's own unit for comparing ways.

> `EXPLAIN` alone only plans. `EXPLAIN ANALYZE` **really runs** the command. With a `DELETE`, the rows are gone afterwards!

## 4. Make it break

[step2_breaks.py](step2_breaks.py) asks for all loans of one member. There is no index for this.

```bash
uv run python -m lessons.lesson_41_indexes.step2_breaks
```

```text
Seq Scan on old_loans  (cost=0.00..9927.00 rows=10 width=27) (actual time=8.581..112.760 rows=10 loops=1)
  Filter: (member_id = 4711)
  Rows Removed by Filter: 499990
  Buffers: shared hit=3677
...
Execution Time: 112.793 ms
```

- **`Seq Scan`** means "sequential": the whole table, from the beginning to the end.
- `Rows Removed by Filter: 499990`: it read half a million rows, and threw nearly all of them away.
- 3677 pages, instead of 4.

This is the sign to look for: **a large `Rows Removed by Filter`, and few rows in the result.**

## 5. Make it right

From [step3_better.py](step3_better.py):

```sql
CREATE INDEX on_member ON old_loans (member_id)
```

```bash
uv run python -m lessons.lesson_41_indexes.step3_better
```

```text
Bitmap Heap Scan on old_loans  (cost=4.50..43.06 rows=10 width=27) (actual time=0.084..0.110 rows=10 loops=1)
  Recheck Cond: (member_id = 4711)
  Heap Blocks: exact=10
  Buffers: shared hit=10 read=3
  ->  Bitmap Index Scan on on_member  (cost=0.00..4.50 rows=10 width=0) (actual time=0.070..0.070 rows=10 loops=1)
...
Execution Time: 0.148 ms
```

Read it from the **inside to the outside**: the line with the arrow happens first. PostgreSQL collects the places from the index, and then fetches all these pages in one go. That is a `Bitmap Heap Scan`. It is as good as an `Index Scan`. `hit` pages were in memory already, and `read` pages were not.

The question did not change. The answer did not change. Only the way did.

### When an index does not help

The program then asks three more questions. `on_member` exists:

```text
CALCULATED     Seq Scan
IN_THE_MIDDLE  Seq Scan
NEARLY_ALL     Aggregate < Seq Scan
```

(Our helper `way` prints only the names of the steps. Read them from right to left: the last one happens first. `Aggregate` counts.)

| Question | Why the index is useless |
|---|---|
| `WHERE member_id + 0 = 4711` | The index holds `member_id`, not a calculated value. The same is true for `lower(title)` |
| `WHERE note LIKE '%4711%'` | In a sorted list, you cannot look for something in the **middle** of a word |
| `WHERE member_id > 5000` | Nine of ten rows fit. Reading all is quicker than jumping. PostgreSQL chose this **on purpose** |

So a `Seq Scan` is not always bad. For a small table, or for most of the rows, it is the best way.

### An index on two columns

"The five **newest** loans of member 4711":

```sql
CREATE INDEX member_then_day ON old_loans (member_id, lent_on)
```

```text
NEWEST         Limit < Index Scan Backward
```

`Backward` means: read from the end. `Limit` stops after five.

Think of a telephone book. It is sorted by family name, and inside that by first name. Here: by member, and inside that by day. So the five newest stand next to each other. No sorting, just read five.

**The order of the columns matters.** Try to find everybody with the first name "Asha" in a telephone book. The next section shows it.

## 6. Make it fast

```bash
uv run python -m lessons.lesson_41_indexes.measure
```

500,000 loans, the middle of 15 runs. Our computer: 6 cores, 14 GB of memory, Python 3.14.4.

| Question | No index | Index `(member)` | Index `(member, day)` |
|---|---|---|---|
| One member | 110.64 ms | 1.12 ms | 1.11 ms |
| The newest five | 110.41 ms | 1.12 ms | 1.05 ms |
| One **day** | 115.47 ms | 115.81 ms | **29.05 ms** |

- One member: about 100 times faster. Most of the 1.12 ms is Python and the way to the server. Inside the database, it was 0.148 ms.
- With only ten loans for each member, sorting costs nothing. For a member with 10,000 loans, the second index would matter.
- Look at the last field. The report says **`Index Scan`** there too, but it needs 26 times as long as for one member. The day is the **second** column, so PostgreSQL had to read the whole index. That is still better than the whole table, because the index is smaller. **The words "Index Scan" alone do not mean "quick".** Look at the time and at the buffers.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| An index | Space, and work with **every** change of the table | Small tables, or columns that nobody asks for |
| An index on two columns | More space | If you always ask for the second one alone |

The next lesson measures what an index costs. The rule until then: **first the slow question, then the index.** Never the other way round.

## What changed in the Smart Library

We looked for missing indexes in our own app, and found three. **PostgreSQL makes no index for a foreign key by itself.**

| Column | Who needs it |
|---|---|
| `loans.book_id` | Deleting a book: the database must check if somebody has it |
| `loans.member_id` | "All my loans", soon |
| `reviews.member_id` | The primary key is `(book_id, member_id)`. It helps only if you begin with the book |

In [models.py](../../app/models.py), it is one word: `index=True`. [Migration 0003](../../migrations/versions/0003_indexes_for_foreign_keys.py) makes them. A test checks that every foreign key has an index.

Our search `GET /books?word=...` looks in the **middle** of the title. A normal index cannot help there. We come back to searching in the part about AI.

## Remember

- Without an index: every row. With an index: a few pages.
- `EXPLAIN ANALYZE` shows the way. Look for `Seq Scan` with a large `Rows Removed by Filter`.
- A calculation on the column, or `%` at the beginning, makes the index useless. Even `LIKE 'Jane%'` needs a special kind of index in most PostgreSQL databases (`text_pattern_ops`).
- With two columns, the first one counts most.
- Foreign keys need their own index.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [PostgreSQL: Using EXPLAIN](https://www.postgresql.org/docs/16/using-explain.html), also about the warning that `ANALYZE` really runs the command
- [PostgreSQL: Multicolumn Indexes](https://www.postgresql.org/docs/16/indexes-multicolumn.html)
- [PostgreSQL: Constraints](https://www.postgresql.org/docs/16/ddl-constraints.html): a foreign key does not make an index by itself
- The reports are real. In [library.py](library.py), we allow only one process for each question, so that the reports stay short. Normally, PostgreSQL may let several processes read a large table together. Then "no index" took about 60 ms on our computer.
- [test_lesson.py](test_lesson.py) checks the claims with fewer rows.
