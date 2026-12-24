# Lesson 48: Exercises

## Easy: split it, or not?

1. The table `members` has 40,000 rows, and is slow when you search for a name.
2. A sensor in each reading room writes every second. There are 2 billion rows. All reports are about one day, and rows older than 90 days must go.
3. The table `loans` has 5 million rows. Most questions are "all loans of member 17".

## Medium: warn before it is too late

In `my_warning.py` in this folder, write `months_ready(engine, today) -> int`. It returns for how many months **after** the current one the parts exist already, without a gap. Then a program can warn you if the number is below 2.

Use `inspect(engine).get_table_names()`, `part_name` and `next_month`.

In `test_my_warning.py`, start with `create(postgres, date(2025, 1, 1), months=12)`. On 10 October 2025, the answer is 2.

```bash
uv run pytest lessons/lesson_48_partitioning/test_my_warning.py
```

## Hard: keep a copy, then throw away

In `my_archive.py`, write `archive(engine, month, folder: Path) -> int`. It writes all visits of this month into a CSV file, removes the part, and returns the number of visits.

1. If writing the file fails, the part must still be there.
2. If the program stops in the middle, there must never be a half-written file with the final name. A good trick: write into `name.part` first, and rename it at the end with `Path.replace`.
3. Nobody may add a visit between the copy and the `DROP`. `LOCK TABLE name IN SHARE MODE` stops all writers until the commit.

Test the normal way, and a folder that does not exist.

## Quiz

1. What is pruning?
2. Why must the date belong to the primary key?
3. Why did every visit fail in the first minute of the new year?
4. Why was "count one month" hardly faster with parts?
5. What is the strongest reason for partitioning?
