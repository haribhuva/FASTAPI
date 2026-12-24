# Lesson 47: Exercises

## Easy: which tool?

Which one helps: the slow log, counting the calls, or a replica?

1. The report "all loans of the year" takes 4 seconds.
2. The list of members needs 900 questions.
3. All questions are quick and have an index. At noon, 20,000 visitors read at once, and the processor of the database is at 100 %.

And one more: may the replica answer the question "is this email address already taken?" while somebody registers?

## Medium: count the questions of a page

In `my_counter.py` in this folder, write a context manager `count_questions(engine)`. It gives back a `Counter` with the number of times that each command was sent.

```python
with count_questions(engine) as counted:
    a_normal_day(engine)
print(counted.most_common(2))
```

At the end, it must stop listening. `event.remove` takes the same three things as `event.listen`.

In `test_my_counter.py`, use `fill(postgres, books=5_000)`. Check that the small question was counted 3,000 times, and that nothing is counted after the `with`.

```bash
uv run pytest lessons/lesson_47_slow_queries/test_my_counter.py
```

## Hard: do not write the same warning a thousand times

If a question is always slow, the log fills up with the same line. In `my_report.py`, write `report_slow_once(engine, limit, pause)`. After a warning, the same command is silent for `pause` seconds. Each warning says how often the command was slow since the last warning, and counts itself, such as `(12 times)`.

Several threads may finish at the same moment. Test it with `SELECT pg_sleep(0.02)` and `caplog`.

## Quiz

1. Which expensive question does a slow log not see?
2. Why do we log only the command, and not its values?
3. The server says 95 ms, and the app waited 2,609 ms. Where is the rest?
4. What does "read your own writes" mean?
5. Why is a replica not a backup?
