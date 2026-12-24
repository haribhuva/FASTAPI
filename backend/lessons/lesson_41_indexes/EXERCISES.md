# Lesson 41: Exercises

## Easy: does the index help?

There is an index on `(author, title)`. Which questions can use it well?

1. `WHERE author = 'Jane Austen'`
2. `WHERE title = 'Emma'`
3. `WHERE author = 'Jane Austen' ORDER BY title`
4. `WHERE lower(author) = 'jane austen'`
5. `WHERE author LIKE '%Austen'`

## Medium: a slow question

A librarian asks: "how many loans had book 42 in the year 2020?"

```sql
SELECT count(*) FROM old_loans
WHERE book_id = 42 AND lent_on >= '2020-01-01' AND lent_on < '2021-01-01'
```

In `my_index.py` in this folder:

1. Fill a practice database, as [step3_better.py](step3_better.py) does.
2. Print the report and the time (`explain` and `milliseconds` from [library.py](library.py)).
3. Think of a good index with two columns. Which one comes first?
4. Make it with `do`, and print both again.
5. Then try it with the columns in the other order. Compare the first line with `Buffers`, and add `hit` and `read`.

```bash
uv run python -m lessons.lesson_41_indexes.my_index
```

## Hard: an index in a model

1. In `my_model.py`, write a model `Visit` with `id`, `member_id` and `day: Mapped[date]`, on a `Base` of your own. Give it an index on two columns:

   ```python
   __table_args__ = (Index("ix_visits_member_day", "member_id", "day"),)
   ```

2. In `test_my_model.py`, add 20,000 visits with `session.execute(insert(Visit), rows)`, where `rows` is a list of dictionaries (lesson 34 used the same idea for `update`). Then run `session.execute(text("ANALYZE visits"))`. `ANALYZE` alone is another command than `EXPLAIN ANALYZE`: it collects facts about the values in a table.
3. The test must fail if somebody removes the index later. Use `way` and `explain`, and check that there is no `Seq Scan` for the newest visit of one member.

Why do you need `ANALYZE`? What does the database know about a table that has just been filled?

## Quiz

1. Why is something sorted quicker to search?
2. What does a `Seq Scan` do?
3. Which two numbers in a report show that an index is missing?
4. PostgreSQL has an index, but does not use it. Name two reasons.
5. Is there an index on a foreign key by itself?
