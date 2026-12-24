# Lesson 39: Exercises

## Easy: which way?

Which way would you take: in one step, lock first, or check at the end?

1. A counter shows how often a book was looked at.
2. A librarian opens a form with the facts of a book, and saves it ten minutes later. Meanwhile, a colleague may have changed it.
3. A member returns a book. Python calculates a fee with complicated rules, and writes it to the member's account.

## Medium: many copies at once

A school wants to borrow several copies together. In `my_many.py` in this folder, write `lend_many(session, book_id, member_id, how_many) -> bool`. It takes all copies, or none. For each copy, there is one `Loan`.

In `test_my_many.py`, use `fill(postgres, copies=5)`. Three schools want 2 copies each, at the same moment. `all_at_once` from [library.py](library.py) needs a function with three parameters, so wrap yours:

```python
def two(session: Session, book_id: int, member_id: int) -> bool:
    return lend_many(session, book_id, member_id, 2)
```

How many schools must hear "yes"? What does `count` say?

```bash
uv run pytest lessons/lesson_39_last_copy/test_my_many.py
```

## Hard: the form that is open for ten minutes

Two librarians open the same form. Asha saves a new title. Then Ravi saves, and Asha's title is overwritten. Nobody notices.

1. In `my_version.py`, make a model `Page` with `id`, `title` and `version: Mapped[int] = mapped_column()`, on a `Base` of your own. (The next line uses the name `version`, so here you need the part after `=`.) Give it this line, below the columns:

   ```python
   __mapper_args__ = {"version_id_col": version}
   ```

   SQLAlchemy now adds 1 to `version` with each change, and checks the old number in the `WHERE`.
2. In `test_my_version.py`, let two Sessions read the same page, change it, and commit one after the other. The second commit must raise `StaleDataError`, from `sqlalchemy.orm.exc`.
3. What should an API answer to Ravi? Which status code fits?

## Quiz

1. Why did `CHECK (copies >= 0)` not help?
2. Why is a lock in Python not enough?
3. What does `rowcount == 0` mean in "one step"?
4. Can others read a row that is locked with `FOR UPDATE`?
5. When is the optimistic way slow?
