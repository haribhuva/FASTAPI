# Lesson 31: Exercises

## Easy: the forgotten commit

1. In [step1_works.py](step1_works.py), delete the line `db.commit()` in `add_book`. Start the app, and add a book in `/docs`. Use a title that is not on the shelf yet, such as Persuasion. What is the answer, and why?
2. Now write `db.flush()` in that place, and start the app again. What is the answer? Then ask `GET /books`. What do you see?
3. Which of the two mistakes is more dangerous?

Put `db.commit()` back.

## Medium: remove a book

Copy [step3_better.py](step3_better.py) to `my_books.py` in this folder. Add `DELETE /books/{book_id}`. It answers 204, or 404 if the book does not exist. `db.delete(book)` marks an object to be deleted. The commit does it.

In `test_my_books.py`, write this fixture, and two tests:

```python
@pytest.fixture
def client(tmp_path: Path) -> Iterator[TestClient]:
    engine = create_engine(f"sqlite:///{tmp_path}/library.db")
    Base.metadata.create_all(engine)
    new_session = sessionmaker(engine, expire_on_commit=False)
    app.dependency_overrides[open_database] = lambda: new_session
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    engine.dispose()
```

`app` comes from your own `my_books`, `Base` from the lesson's `models`, and `open_database` from its `step1_works`. `create_engine` comes from `sqlalchemy`, and `sessionmaker` from `sqlalchemy.orm`. **Careful:** in the test, `Path` comes from `pathlib`, and not from FastAPI.

```bash
uv run pytest lessons/lesson_31_db_fastapi/test_my_books.py
```

## Hard: all or nothing

Add `POST /books/many` to `my_books.py`. It receives a **list** of new books (`new_books: list[NewBook]`), and adds all of them, or none. If one title is taken, it answers 409, and no book of the list is saved.

- `db.add_all([...])` adds a list of objects.
- How many commits do you need?

Write a test that sends three books, with the third title taken already. Afterwards, `GET /books` must show only the old book.

## Quiz

1. Why does each request get its own Session?
2. Why is a commit after `yield` dangerous?
3. What is the difference between `NewBook`, `Book` and `PublicBook`?
4. Why do we let the table decide whether a title is free?
5. Why must a test replace `open_database` before `with TestClient(app)`?
