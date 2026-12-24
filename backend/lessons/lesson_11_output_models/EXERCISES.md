# Lesson 11: Exercises

## Easy: three lists

The library keeps this about each **loan**: its number, the member's number, the book's number, the date it is due, and a
private note by the librarian, such as "always late".

Write three lists: what a member may **send** to borrow a book, what we **keep**, and what the member may **see**.

## Medium: build it

In `my_loans.py` in this folder, write the three models, and an app with `POST /loans` and `GET /loans`. Use these fields:

- The member sends `member_id` and `book_id`.
- The library also keeps `id`, `due` and `note`.
- The answer shows only `id`, `book_id` and `due`.

Return the stored loan, and use `response_model` as in step 3. Give every new loan the private note `"none"`. Keep the date
as text, such as `"2026-12-31"`, and let the library set it.

Start it from `backend`:

```bash
uv run uvicorn lessons.lesson_11_output_models.my_loans:app --reload
```

Check in `/docs` that the note never comes out. This `GET /loans` still shows everybody's loans to everybody. Part D
teaches how to show people only their own.

## Hard: a test that guards the future

In `test_my_loans.py`, write a test that checks the **exact** labels in an answer. Start with:

```python
from fastapi.testclient import TestClient

from lessons.lesson_11_output_models.my_loans import app

client = TestClient(app)
```

`client.post("/loans", json={"member_id": 1, "book_id": 7}).json()` sends a dictionary as a JSON body, and gives you the
answer as a dictionary. Call it `answer`. Then check:

```python
assert set(answer) == {"id", "book_id", "due"}
```

Curly brackets **without** colons make a **set**: a group of values with no order. `set(answer)` gives the labels of the
dictionary as a set.

1. Why is this better than checking that `"note"` is missing?
2. Add a new private field, `fine_history`, to your stored model, and give it a value in
   the function that makes the loan. Run the test.
3. Now make the mistake: add it to the model that members see. What does the test say?

## Quiz

1. Why does an allow list fail more safely than a list of forbidden things?
2. What is mass assignment?
3. A function has both a hint after `->` and a `response_model`. Which one decides what goes out?
4. Does `SecretStr` make it safe to store passwords?
5. Why must the visitor not choose their own `id`?
