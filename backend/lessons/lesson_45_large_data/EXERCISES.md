# Lesson 45: Exercises

## Easy: which way?

1. The average number of stars of a book with 90,000 reviews
2. A file with 3 million old loans, once
3. A form with one new member
4. Write all 400,000 members into a text file, one line for each

## Medium: write a file without filling the memory

In `my_export.py` in this folder, write `export(engine, file: Path) -> int`. It writes all visits into a CSV file, with the columns `id`, `member_id` and `room`, and returns their number. Use `yield_per`, and Python's `csv.writer`:

```python
with file.open("w", newline="") as out:
    writer = csv.writer(out)
    writer.writerow(["id", "member_id", "room"])
```

In `test_my_export.py`, fill the table with `copy_in(postgres, 5_000)`, export it, and count the lines.

```bash
uv run pytest lessons/lesson_45_large_data/test_my_export.py
```

## Hard: a file with mistakes

In `my_import.py`, write `import_visits(engine, lines) -> tuple[int, int]`. Each line is a text such as `"17,Room 4"`. A real file has a line break at the end of each line: `"17,Room 4\n"`. Some lines are broken, such as `"abc,Room 4"`, `"17"`, `"17,"`, or a number that is too large for the column (above 2,147,483,647).

1. Good lines go into the table, in batches of 1,000, with one commit at the end. Broken lines are only counted.
2. Return both numbers: added, and broken.
3. `lines` may be very long, so do not make a list of it.

Two things that help: `text.isdecimal()` is true if a text has only digits. And `nonlocal broken` lets an inner function change the variable `broken` of the function around it.

Test it with 2,500 good lines and 5 broken ones.

Then think: is it right to leave out broken lines quietly? What would the school want to know?

## Quiz

1. Why was the program killed without an error in the log?
2. What does `yield_per=1_000` do?
3. Why must you not write `.all()` behind it?
4. Why is one commit for each row so slow?
5. What do you lose if you use `insert` with a list instead of objects?
