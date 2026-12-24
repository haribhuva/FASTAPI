# Lesson 43: Exercises

## Easy: quick or dangerous?

The table has 40 million rows. Which commands are dangerous, and what would you do?

1. `ALTER TABLE books ADD COLUMN shelf text`
2. `CREATE INDEX on_author ON books (author)`
3. `UPDATE books SET language = 'en'`
4. `ALTER TABLE books ADD COLUMN pages integer DEFAULT 0`
5. `ALTER TABLE books ADD CONSTRAINT c CHECK (copies >= 0)`

## Medium: clean up in batches

In `my_cleanup.py` in this folder, write `delete_old(engine, until, size=1_000) -> int`. It deletes all books with `id <= until`, but never more than `size` in one transaction. It returns the number of transactions that deleted something.

Hint: this deletes at most 1,000 rows:

```sql
DELETE FROM books WHERE id IN
    (SELECT id FROM books WHERE id <= :until ORDER BY id LIMIT :size)
```

In `test_my_cleanup.py`, use `fill(postgres, books=5_000)`, and delete the first 2,500. How many transactions do you expect?

```bash
uv run pytest lessons/lesson_43_safe_changes/test_my_cleanup.py
```

## Hard: a rule for old and new rows

Every book must have a title of at least 1 character. But some old books have an empty title.

In `my_rule.py`, write `add_title_rule(engine)`:

1. Add the rule with `NOT VALID`, using `change_politely`.
2. Give all books with an empty title the title "Unknown".
3. Validate the rule.

In `test_my_rule.py`, make 1,000 books and empty the title of three of them. Afterwards, there must be no empty title, and a new book with an empty title must be refused.

Why does step 1 come **before** step 2?

## Quiz

1. Why can a change that takes 1 thousandth of a second block everybody for minutes?
2. Why is `DEFAULT 'unknown'` quick, and a random default slow?
3. Name two special things about `CREATE INDEX CONCURRENTLY`.
4. Why do we commit after each batch?
5. What does "expand, move, contract" mean?
