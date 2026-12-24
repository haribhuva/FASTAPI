# Lesson 48: Partitioning (optional)

After this lesson you can decide whether a huge table should be split into parts. Most of the time, the answer is no.

> All numbers come from real runs with PostgreSQL 16.16, installed directly on a computer, without Docker.

## 1. The problem

The reading rooms write down each visit. The table has grown for years. The law says: visits may be kept for three years, and then they must go.

So each month, somebody runs a `DELETE` for a million old rows. PostgreSQL marks each row as dead, and writes that down. Then it must clean up. The disk is busy for a long time, and the table does not become smaller.

## 2. First principles

**Partitioning** means: one table for you, but many smaller tables on the disk. Each small table is a **part** (a *partition*). A rule decides which row goes where. A typical rule is the month.

This gives you two things:

1. If a question names the month, PostgreSQL reads **only this part**. This is called **pruning**, like cutting off branches that you do not need.
2. Throwing away a whole part is quick. The database removes a file, instead of a million rows.

**In the library:** the visit cards are not in one endless drawer, but in one box for each month. "How many in May?" You open one box. "Away with January 2023!" You throw away one box.

**Where this picture stops being accurate:** with one endless drawer, you would have to look at each card. A database has indexes (lesson 41), so it finds the month in one big table quickly too. So the first advantage is much smaller than most people think. We will measure it.

## 3. Make it work

[step1_works.py](step1_works.py) makes one table with 36 parts:

```sql
CREATE TABLE visits (id bigint NOT NULL, visited_on date NOT NULL, ...,
    PRIMARY KEY (id, visited_on)) PARTITION BY RANGE (visited_on);

CREATE TABLE visits_2024_05 PARTITION OF visits
    FOR VALUES FROM ('2024-05-01') TO ('2024-06-01');
```

`FROM` belongs to the part, and `TO` does not. So the 1st of June goes into the next box. Your code still writes to `visits`, and reads from `visits`.

```bash
uv run python -m lessons.lesson_48_partitioning.step1_works
```

```text
one month: ['visits_2024_05']
```

We asked `EXPLAIN` which tables it reads for the question about May 2024. It was one of 36.

## 4. Make it break

```bash
uv run python -m lessons.lesson_48_partitioning.step2_breaks
```

```text
new year: no partition of relation "visits" found for row
only the id: unique constraint on partitioned table must include all partitioning columns
visits of one member: PostgreSQL looks into 36 parts
```

1. **Happy New Year!** Nobody made a box for January 2026. At midnight, every visit is refused.
2. **The key.** A primary key with only `id` is not allowed. Each part has its own index, and nobody can check all parts at once. So the date must belong to the key. The price: the **same id in two different months** is allowed now.
3. **A question without the date** must look into all 36 parts.

## 5. Make it right

[step3_better.py](step3_better.py) has two small jobs that may run every night.

```python
def prepare(engine: Engine, today: date, ahead: int = 3) -> None:
    month = today.replace(day=1)
    for _ in range(ahead + 1):
        add_month(engine, month)
        month = next_month(month)
```

- `prepare` makes the parts for the next three months. It uses `CREATE TABLE IF NOT EXISTS`, so it does no harm if it runs again. If the job is broken, you have three months to notice.
- `forget_before` finds the parts that are completely too old, and removes them with `DROP TABLE`.

```bash
uv run python -m lessons.lesson_48_partitioning.step3_better
```

```text
the new year has begun
removed: ['visits_2023_01', 'visits_2023_02']
```

Adding and removing parts needs strong locks for a moment. So set a `lock_timeout`, as in lesson 43.

## 6. Make it fast

[measure.py](measure.py) puts one million visits into one normal table, and into 36 parts. Both have the same indexes.

```bash
uv run python -m lessons.lesson_48_partitioning.measure
```

Our computer: 6 cores, 14 GB of memory, Python 3.14.4.

| Job | One table | 36 parts |
|---|---|---|
| Count one month | 17.1 ms | 14.1 ms |
| All visits of one member | **2.1 ms** | 4.0 ms |
| Remove one month | 65 ms | **10 ms** |

A second run gave almost the same numbers.

- Counting one month is hardly quicker. The index had done that work already.
- The question without a date is **slower** with parts.
- Only the throwing away is really better. The `DELETE` here had only about 28,000 rows. And its time does not include the cleaning up afterwards.

So a table is **not** split "to make everything faster".

## 7. Trade-offs

| You win | You pay |
|---|---|
| Old data disappears in a moment | A job that makes new parts. If it fails, writing stops |
| Questions with the date read one part | Questions without it read all parts |
| Each part can be cleaned up alone | No rule "unique" without the date |
| | More complicated migrations. Later, an existing table can become one large part. To split its old rows, you must copy them |

The PostgreSQL manual gives a rule of thumb: it is worth it when the table is **larger than the memory** of the server.

**Ask in this order:**

1. Is there an index that fits? (lesson 41)
2. Can old rows go, a few thousand at a time? (lesson 43)
3. Do nearly all questions name the date, and must whole months disappear? Only then: partitioning.

## What changed in the Smart Library

Nothing. Our largest table is far smaller than the memory. Saying "no" for a good reason is also a result.

## Remember

- One table for you, many small ones on the disk.
- The strongest reason is throwing away old data, not speed.
- The column of the rule must be in every unique key, and should be in every question.
- Make new parts early, by a job.

Now try the [exercises](EXERCISES.md). Then comes [Checkpoint C](../checkpoint_c/README.md), the end of this part.

## Sources and checks

- [PostgreSQL: Table Partitioning](https://www.postgresql.org/docs/16/ddl-partitioning.html), with the rule of thumb about memory, and the rule about unique keys
- [test_lesson.py](test_lesson.py) checks the claims. The numbers come from real runs of [measure.py](measure.py).
