# Lesson 25: Exercises

## Easy: ask the shelves

Save this as `my_questions.py` in this folder:

```python
from contextlib import closing

from lessons.lesson_25_sql.step3_better import add_book, open_library

with closing(open_library(":memory:")) as db:
    add_book(db, "111", "Emma", "Jane Austen", 2)
    add_book(db, "222", "Persuasion", "Jane Austen", 0)
    add_book(db, "333", "Dune", "Frank Herbert", 4)

    for row in db.execute("SELECT title FROM books"):
        print(dict(row))
```

`":memory:"` is a database without a file. It disappears when the program ends.

```bash
uv run python -m lessons.lesson_25_sql.my_questions
```

`dict(row)` shows a row with the names of its columns. Change the text inside `db.execute(...)` once for each question, and run the file again. Find:

1. the titles by Jane Austen, in the order of the alphabet
2. the title and the copies of all books with at least one copy
3. the number of books
4. the title of the book with the most copies (`ORDER BY copies DESC` puts the largest first)

## Medium: members

In `my_members.py`, make a table `members` with an `id`, a `name` and an `email`. Its rules: the name must not be missing or empty, and no two members have the same email address. Use `STRICT`.

Write `add_member(db, name, email)`, which returns the new number, and `find_member(db, email)`, which returns a row or `None`.

In `test_my_members.py`, write three tests: a member can be found again, the same email address is refused twice (`pytest.raises(sqlite3.IntegrityError)`), and an empty name is refused. Write a fixture that opens `":memory:"` with `sqlite3.connect`, makes the table, and
hands over the connection with `yield`. Without a `row_factory`, each row is a normal tuple, which is easy to compare.

```bash
uv run pytest lessons/lesson_25_sql/test_my_members.py
```

## Hard: lend a copy

In `my_loans.py`, write `take_copy(db, book_id) -> bool`. It makes the number of copies smaller by one. It returns `False` if the book does not exist, or if no copy is left.

- Import `add_book` and `open_library` from `lessons.lesson_25_sql.step3_better`.
- Use **one** `UPDATE`, without a `SELECT` before it. SQL can calculate: `SET copies = copies - 1`. And `WHERE` can hold two conditions, joined with `AND`.
- Look at `rowcount`.

Test it in `test_my_loans.py`: a book with one copy can be taken once, and not twice.

Then think: what could go wrong with two steps, first a `SELECT` for the copies and then an `UPDATE`, when two members come at the same moment?

## Quiz

1. What is a primary key, and why is a title a bad one?
2. What happens if you forget `commit()`?
3. Why is a `?` safe, and glued text not?
4. What does `UPDATE books SET copies = 0` do?
5. Pydantic already checks each new book. Why should the table check it again?
