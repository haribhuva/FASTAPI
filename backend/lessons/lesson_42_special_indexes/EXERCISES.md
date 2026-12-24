# Lesson 42: Exercises

## Easy: yes or no?

Would you make this index? Say why.

1. On `members.name`, "because somebody may search for it one day"
2. On `books.author`, where visitors search 1,000 times a day, and which changes nearly never
3. A partial index `WHERE returned_on IS NOT NULL`, if 99 of 100 loans have come back
4. On a table that takes in 5,000 rows each second, and is read once a month

## Medium: a rule with an exception

A librarian may have many shifts. But only **one** may be open, which means that `ended_at` is empty.

1. In `my_shifts.py` in this folder, write a model `Shift` with `id`, `librarian_id` and `ended_at: Mapped[datetime | None]`, on a `Base` of your own. Add an `Index` with `unique=True` and `postgresql_where=text("ended_at IS NULL")`.
2. In `test_my_shifts.py`, test three things: two finished shifts are fine, one more open shift is fine, and a second open one raises an `IntegrityError`.

```bash
uv run pytest lessons/lesson_42_special_indexes/test_my_shifts.py
```

Why is this rule better than looking first, "is there an open shift?", in Python?

## Hard: what does it cost?

In `my_cost.py`, use `fill`, `do` and `seconds_for_new_loans` from this lesson. Measure how long 50,000 new loans take

1. with no extra index,
2. with one index on `(member_id)`,
3. with `COVERING` instead,
4. with the partial index `OPEN_LOANS` instead.

Use a new practice database for each one, with 200,000 loans. One run says little, because the disk is sometimes busy. So add the loans five times, and take the middle time. Which one costs least, and why?

## Quiz

1. Why does each index slow down writing?
2. A partial index has `WHERE returned_on IS NULL`. Your question does not contain this. What happens?
3. What does `INCLUDE` do?
4. When does a covering index pay off?
5. An index has `idx_scan = 0`. May you remove it at once?
