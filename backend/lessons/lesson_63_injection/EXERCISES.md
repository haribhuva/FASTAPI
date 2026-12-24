# Lesson 63: Exercises

## Easy: open or closed?

`word` comes from a visitor. Is there an injection?

1. `text(f"SELECT * FROM books WHERE title = '{word}'")`
2. `text("SELECT * FROM books WHERE title = :word")` with `{"word": word}`
3. `select(Book).where(Book.title == word)`
4. `select(Book).order_by(text(word))`
5. `subprocess.run(["ls", word])`

## Medium: two directions

In `my_sort.py`, write an app with `GET /books?sort=-pages`. A minus means: the largest first. Allowed are `title`, `-title`, `pages` and `-pages`. Everything else gets a 422.

Use `Book` and `filled` from `library.py`. `Book.pages.desc()` sorts in the other direction. In the test, also send the evil `sort` from step 2.

```bash
uv run pytest lessons/lesson_63_injection/test_my_sort.py
```

## Hard: a thief who counts

A colleague has repaired the sorting. But there is a new route, which shows only a **number**: `GET /count?word=...` answers how many books have this word in the title. Inside is still an f-string:

```python
f"SELECT count(*) FROM books WHERE title LIKE '%{word}%'"
```

In `my_thief.py`, write this weak app, and `steal(client) -> str`, which finds the door code with it. In `my_count.py`, write the safe version. Test both with the same thief.

Hint: what is the number for `zzz%' OR (a yes-or-no question) --`?

## Quiz

1. Why can the database not see where the data begins?
2. What is a bound parameter?
3. Why can the name of a column not be a bound parameter?
4. What is a blind injection?
5. Why is it a bad idea to forbid the letter `'`?
