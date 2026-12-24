# Lesson 24: Exercises

## Easy: what is wrong with this test?

Each test is green. Say why it is weak, and how you would repair it.

```python
def test_a() -> None:
    assert late_fee(date(2026, 3, 10), date(2026, 3, 11)) > 0


def test_b() -> None:
    client.put("/loans/8", params={"due": "2026-03-10"})
    assert client.get("/loans/8/fee").status_code == 200


def test_c() -> None:
    # The loan was due on 1 December 2025, and it was lent in another test.
    assert client.get("/loans/9/fee").json() == {"cents": 100}
```

## Medium: April

In `test_april.py` in this folder, write a fixture `client` for which it is always **1 April 2026**, with an empty store. Copy the idea from [step3_better.py](step3_better.py). The names `LoanStore`, `app`, `get_store` and `get_today` come from
`lessons.lesson_24_testing.library`.

Then write one test with `parametrize`, which lends a book and checks the fee. Choose at least four due days: today, yesterday, the day for which the fee just reaches 100, and one day earlier than that.

```bash
uv run pytest lessons/lesson_24_testing/test_april.py
```

Finally, change `HIGHEST_FEE` in `library.py` to 200. Does your test turn red? Then put the old value back.

## Hard: the test comes first

A member brings a book back: `DELETE /loans/{book_id}`. It answers 204, and afterwards the fee of this book gives 404. If the book was not lent, it answers 404 too.

1. Copy `library.py` to `my_library.py`, in the same folder. Change only the copy.
2. In `test_my_library.py`, write a `client` fixture for `my_library`, and **two tests** for the new rule.
3. Run them. Both must fail. Read why.
4. Now write the route, and run them again.

Hints: `@app.delete("/loans/{book_id}", status_code=204)` makes the route. `del store.due[book_id]` takes a loan out of the dictionary. If the 404 test is already green
before you write the route, your check is too weak. Did you write `!= 200`? Look at the status that you really get, and check the text in `detail` too.

## Quiz

1. What are the three parts of a test?
2. Why is it bad when a test needs another test?
3. When does the code after `yield` in a fixture run?
4. Why do we test most borders with the plain function, and not through the API?
5. All tests are green. How can you find out whether they are any good?
