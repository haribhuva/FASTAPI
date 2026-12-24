# Lesson 8: Exercises

Make a file called `my_api.py` in this folder. Copy `step1_works.py` into it, and work there.
Start it from `backend` with:

```bash
uv run uvicorn lessons.lesson_08_first_api.my_api:app --reload
```

If another server is still running, stop it first with Ctrl+C.

## Easy: opening hours

Add `GET /hours`. It gives back a dictionary with `opens` and `closes`, such as `09:00` and
`18:00`. Then find it in `/docs`, and run it from there.

## Medium: count the books

Add `GET /books/count`. It gives back `{"count": 2}`. Work the number out from `BOOKS`. Do not
type 2 yourself. `len(BOOKS)` counts the items in a list.

Which type hint do you need? The label is text, but the value is a whole number.

Now give a wrong type hint on purpose, `-> list[str]`, and visit the address. What does the
visitor see? What does the terminal say? Look a little above the end. Then put the correct hint back.

## Hard: test your API

Make `test_my_api.py` in the same folder. Start it with:

```python
from fastapi.testclient import TestClient

from lessons.lesson_08_first_api.my_api import app

client = TestClient(app)
```

Write tests for:

1. `/hours` answers 200, with both times
2. `/books/count` gives the same number as the length of the list from `/books`
3. an unknown address answers 404

Run them in a second terminal, or after you stop the server. The tests do not need it:

```bash
uv run pytest lessons/lesson_08_first_api/test_my_api.py
```

Then damage `/hours` on purpose. Delete only the word `return`, and keep the rest of that line. Remove
the type hint too, because it would catch the mistake for you. Does your first test notice? If you check only the status code, it will not.

## Quiz

1. What does Uvicorn do, and what does FastAPI do?
2. What does `@app.get("/books")` mean?
3. Two functions use the same method and path. Which one answers?
4. Why is a 500 sometimes better than a 200?
5. Where do the pages at `/docs` get their information?
