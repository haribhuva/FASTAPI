# Lesson 17: Solutions

## Easy

1. 404: "Member not found."
2. 500: "Something went wrong on our side." The visitor cannot free our disk, so we do not mention it.
3. 409: "You already have ten books. Bring one back first."
4. 500: "Something went wrong on our side."

## Medium

```python
class TooManyBooksError(LibraryError):
    status_code = 409
    code = "too_many_books"
    detail = "You already have ten books. Bring one back first"
```

Book 3 goes into the dictionary, `BOOKS = {1: "Dune", 2: "Emma", 3: "Kim"}`, and `save_loan` gets two more lines, above the last `raise`:

```python
if book_id == 3:
    raise TooManyBooksError
```

You did not have to change any handler. The one for `LibraryError` answers the whole family.

## Hard

```python
from fastapi.testclient import TestClient

from lessons.lesson_17_errors.my_errors import app

client = TestClient(app, raise_server_exceptions=False)


def test_a_surprise_shows_no_private_details() -> None:
    response = client.post("/books/1/borrow")
    assert response.status_code == 500
    assert "password" not in response.text


def test_bad_input_is_not_repeated() -> None:
    response = client.post("/members", json={"name": "Asha", "password": "short-one"})
    assert response.status_code == 422
    assert "short-one" not in response.text
```

```bash
uv run pytest lessons/lesson_17_errors/test_my_errors.py
```

Without the handler, the second test fails. FastAPI's own answer repeats the refused value, under the label `input`.

## Quiz

1. `detail` is for people and may change. `code` is for programs and stays the same.
2. Programs look at the status first, and 200 says that all is well.
3. It also catches errors that already had a good answer, such as a 404. And it hides mistakes that you should see.
4. Search for it in the log. The full error stands below that line.
5. When it can do something useful about it, such as trying again.
