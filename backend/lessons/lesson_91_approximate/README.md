# Lesson 91: Approximate vector search

*Optional. No core lesson needs it.*

After this lesson you can search in very many texts quickly, and you know what you give up for it.

## 1. The problem

In lesson 90, 100,000 texts needed about 100 ms. With a million, it would be about a second for each question. And with ten visitors at once, the database would do nothing else.

A normal index does not help. It puts all values in **one** order, from small to large (lesson 41). Our texts have 384 directions. No single order fits all of them.

## 2. First principles

You look for a house in a strange city. You do not walk past every house. You go to somebody who knows the area. They send you to a friend who lives nearer. And so on, until nobody knows a nearer one.

An **HNSW** index works like that. Each text knows a few neighbours. There are also a few "far travellers" on upper floors, for the big steps at the beginning.

This is fast. But perhaps you miss a house, because nobody on your way knew it. So the answer is **approximate**: almost always right, but not guaranteed.

How good is it? We count: of the ten texts that are really nearest, how many did we find? This share is called **recall**.

## 3. Make it work

```sql
CREATE INDEX near ON texts USING hnsw (meaning vector_cosine_ops)
WITH (m = 16, ef_construction = 64)
```

- `vector_cosine_ops`: for the cosine distance `<=>`. The index helps only for exactly the distance that it was made for.
- `m`: how many neighbours each text knows.
- `ef_construction`: how carefully the neighbours are chosen while the index is made.

```bash
uv run python -m lessons.lesson_91_approximate.step1_works
```

```text
index made in 3.1 s
Limit  (cost=513.45..530.83 rows=10 width=12)
  ->  Index Scan using near on texts  (cost=513.45..9200.00
        Order By: (meaning <=> '[-0.08029,0.035132,-0.027066
```

PostgreSQL uses it only for `ORDER BY distance LIMIT ...`, from small to large.

## 4. Make it break

A visitor wants only books for children. In our table, that is one text in a hundred.

```bash
uv run python -m lessons.lesson_91_approximate.step2_breaks
```

```text
rows for each question: [0, 0, 0, 0, 0, 2, 0, 1, 0, 0]
```

We wanted ten each time. There are 200 texts for children in the table. What happened?

The index brought only its 40 nearest texts. (40 is the default of a setting called `ef_search`. More about it in section 6.) **Afterwards**, PostgreSQL threw away all that were not for children. Almost nothing was left. No error, only an empty page.

## 5. Make it right

```bash
uv run python -m lessons.lesson_91_approximate.step3_better
```

```text
rows for each question: [10, 10, 10, 10, 10, 10, 10, 10, 10, 10]
```

```sql
SET LOCAL hnsw.iterative_scan = strict_order
```

Now the index goes on searching until there are enough rows. **Since pgvector 1.0, this is the normal way.** In our step 2, we switched it off. In version 0.8, it was off unless you asked for it. So look which version your server has:

```sql
SELECT extversion FROM pg_extension WHERE extname = 'vector';
```

Even now, there is an end: after 20,000 visited rows (`hnsw.max_scan_tuples`), it gives up. For a very rare condition, a normal index on this condition is better. Then few rows are left, and an exact search in them is quick.

## 6. Make it fast

50,000 texts. `ef_search` says how many candidates the search keeps in mind on its way. You set it inside a transaction: `SET LOCAL hnsw.ef_search = 100`.

```bash
uv run python -m lessons.lesson_91_approximate.measure
```

| | Time | Finds of the true ten |
|---|---|---|
| No index | 112.8 ms | 100% |
| `ef_search` 10 | 3.0 ms | 86% |
| `ef_search` 40 (default) | 3.3 ms | 100% |
| `ef_search` 100 | 3.6 ms | 100% |
| `ef_search` 400 | 7.8 ms | 100% |

(In lesson 90, 100,000 texts needed about the same time as 50,000 here. It was another program, and another run. So compare only the numbers inside one table.)

About 30 times as fast. And the best place is easy to see: with 40, we find everything here. With 400, we only wait longer.

The price: the index took 20 seconds to make, and it has 102 MB. That is more than the texts themselves.

**A trap that caught us.** Our first test said: everything finds 100%. That was too good to be true. The driver psycopg keeps the plan of a question that it has sent a few times. We had first asked **without** the index, and this plan stayed. So the index was never used. Look at `EXPLAIN`, and at the time, before you believe a good number.

(Our vectors are made up, but they stand in groups like real ones. With your texts, the recall is another one. Measure it: compare with the exact search, as [library.py](library.py) does.)

## 7. Trade-offs

| Way | When |
|---|---|
| Exact, without an index | Up to some ten thousand texts, or if a `WHERE` leaves only a few |
| HNSW | Many texts, many questions. It costs memory, and slows down adding |
| IVFFlat, the other index of pgvector | Made more quickly, and smaller. But it finds less at the same speed |
| A database only for vectors | Many millions of texts. Then you have two databases that must agree |

An index wants to be in memory. If it does not fit, it becomes slow.

## What changed in the Smart Library

Nothing. Our library has a few thousand passages at most, and there the exact search is quick enough. It finds everything, and needs no care. An index that you do not need only costs.

If you need it one day: make it with `CREATE INDEX CONCURRENTLY` (lesson 43).

> **In Docker**, PostgreSQL gets only 64 MB of shared memory. Building our index then ends with `could not resize shared memory segment ... No space left on device`, although the disk is not full. We saw this error, and that is why `compose.yaml` has the line `shm_size: 1gb`.

## Remember

- Approximate means: fast, but perhaps one is missing. Recall says how many.
- `ef_search` is the wheel between speed and accuracy.
- A condition together with such an index can leave too few rows. Test it.
- First measure whether exact search is too slow at all.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [pgvector: HNSW, filtering, iterative index scans](https://github.com/pgvector/pgvector#hnsw) and its [list of changes](https://github.com/pgvector/pgvector/blob/master/CHANGELOG.md)
- [Malkov and Yashunin: the idea of HNSW](https://arxiv.org/abs/1603.09320)
- Measured with pgvector 1.0.0. [test_lesson.py](test_lesson.py) checks the claims with fewer texts.
