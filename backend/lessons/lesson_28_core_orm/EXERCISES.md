# Lesson 28: Exercises

## Easy: which tool?

Choose for each: objects, rows, or a number from the database.

1. Show the titles of 50 books in a list
2. How many books did Jane Austen write?
3. Correct the spelling of one author
4. Which author has the most books?

## Medium: search with select

In `my_search.py` in this folder, write two functions:

- `titles_by(session, author) -> list[str]`: the titles of one author, in the order of the alphabet
- `books_of_each_author(session) -> dict[str, int]`: how many books each author has

`select(...)` has the methods `.where(...)`, `.order_by(...)` and `.group_by(...)`. `func.count()` counts rows. `session.execute(question)` gives rows with several columns, and you can go through them with `for author, number in ...`.

`Base`, `Book`, `Loan` and `make_engine` come from `lessons.lesson_28_core_orm.models`, `Session` from `sqlalchemy.orm`, and `select` and `func` from `sqlalchemy`.

In `test_my_search.py`, use this fixture. Before the `yield`, add three books, and commit them:

```python
@pytest.fixture
def session(tmp_path: Path) -> Iterator[Session]:
    engine = make_engine(tmp_path / "library.db")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    engine.dispose()
```

```bash
uv run pytest lessons/lesson_28_core_orm/test_my_search.py
```

## Hard: lend with objects

Lesson 27 lent a book with two SQL commands. In `my_lending.py`, do it with objects: write `lend(session, book_id, member) -> bool`.

- Find the book with `session.get`. If it is missing, or has no copy left, return `False`.
- Make its `copies` smaller by one, and add a `Loan`.
- **Do not commit** in this function. The caller decides when the job is finished.

Test that a book with one copy can be lent only once. Test also that nothing is saved if the caller does not commit: call `session.rollback()` after `lend`, and then look at the copies again.

Copy the fixture into `test_my_lending.py`. Put in one book with one copy. Its `id` is 1.

```bash
uv run pytest lessons/lesson_28_core_orm/test_my_lending.py
```

Then think: two members ask for the last copy at the same moment, each with a Session of their own. Is your function safe? Compare it with the `UPDATE ... WHERE copies > 0` from lesson 27.

## Quiz

1. What is the difference between Core and the ORM?
2. What is the difference between a Pydantic model and a SQLAlchemy model?
3. Why does each request get its own Session?
4. What happens when you change an attribute of an object, and then commit?
5. Why is `sum(book.copies for book in ...)` a bad idea for 100,000 books?
