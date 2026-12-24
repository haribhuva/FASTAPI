# Lesson 44: Exercises

## Easy: offset or cursor?

1. A phone app that loads more loans while you scroll
2. The 45 opening hours and rules of the library, on three pages
3. A program that copies all 2 million old loans to another system
4. A table for librarians, where they want to jump to page 12

## Medium: read the whole library

The app is running. In `my_reader.py` in this folder, write `all_books(client) -> list[dict]`. It asks `GET /books?limit=2&after=...` again and again, until an empty list comes. `client` is a `TestClient`.

In `test_my_reader.py`, use this small fixture. It gives you the real app with a database of its own:

```python
from app.conftest import client, engine, new_session  # noqa: F401
```

Add four more books, so that there are 7. Check that every number comes exactly once.

```bash
uv run pytest lessons/lesson_44_pagination/test_my_reader.py
```

Why does your loop not need the number of all books?

## Hard: go back

In `my_back.py`, write `page_before(session, cursor, size) -> Page`. It returns the books just **before** the cursor, in the normal order.

Hint: turn the order round with `.desc()` for both columns, use `<`, and turn the list round at the end. `some_list[::-1]` does that.

Test it: read three pages forward with `page_after` from [step3_better.py](step3_better.py). Make a cursor from the **first** book of page 3, and go back. You must get page 2.

## Quiz

1. Why is `OFFSET 100000` slow, although there is an index?
2. Why did book 3 come twice?
3. Why does the order need a unique column at the end?
4. How do we find out if there is a next page, without counting?
5. Is a cursor a secret?
