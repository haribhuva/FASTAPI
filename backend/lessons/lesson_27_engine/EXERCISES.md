# Lesson 27: Exercises

## Easy: read the log

In [step1_works.py](step1_works.py), change `engine.begin()` to `engine.connect()`, and run it again.

1. Which word stands now at the end of the second part?
2. What happened to the new copy of Dune?
3. Name two ways to repair it.

Then put `begin()` back.

## Medium: bring it back

In `my_returns.py` in this folder, write `bring_back(engine, loan_id)`. In one transaction, it deletes the loan, and adds one copy to the book. If the loan does not exist, it raises a `LoanNotFoundError` of your own, and nothing changes.

- `DELETE FROM loans WHERE id = :id RETURNING book_id` deletes the loan, and gives back the number of its book. `connection.execute(...).scalar_one_or_none()` takes that one value, or `None` if there was no such loan.

In `test_my_returns.py`, test both cases. This fixture gives each test a fresh database:

```python
@pytest.fixture
def engine(tmp_path: Path) -> Iterator[Engine]:
    engine = make_engine(tmp_path / "library.db")
    fill(engine)
    yield engine
    engine.dispose()
```

`Engine` comes from `sqlalchemy`. `make_engine`, `fill`, `copies` and `number_of_loans` come from `lessons.lesson_27_engine.library`. `Iterator` comes from `collections.abc`, and `Path` from `pathlib`.

Lend a book with `lend` from step 3. Use any name except Ravi, because `lend` crashes for that name on purpose. In a fresh database, the first loan has the number 1.

```bash
uv run pytest lessons/lesson_27_engine/test_my_returns.py
```

## Hard: two books or none

A member wants two books for a journey, and only together. In `my_journey.py`, write `lend_all(engine, book_ids, member)`. If one of the books has no copy left, the member gets **none** of them.

You may use `TAKE_COPY`, `WRITE_LOAN` and `NoCopyLeftError` from step 3. In `test_my_journey.py`, show with a test that the first book is back on the shelf when the second one is missing.

Then answer: why can you not simply call `lend` twice?

## Quiz

1. How many engines does an app need, and how many connections?
2. What happens at the end of `with engine.connect()` if you did not commit?
3. What does "all or nothing" mean for lending a book?
4. Why should you not send an email inside a transaction?
5. You see "QueuePool limit reached". What do you look for first?
