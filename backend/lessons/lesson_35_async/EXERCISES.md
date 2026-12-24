# Lesson 35: Exercises

## Easy: where does `await` belong?

Which of these lines need `await`? `session` is an `AsyncSession`.

1. `session.add(Book(title="Dune"))`
2. `session.get(Book, 1)`
3. `book.title = "Emma"`
4. `session.commit()`
5. `session.scalars(select(Book))`
6. `session.refresh(book, ["reviews"])`

## Medium: repair it twice

This function raises an error:

```python
async def average_stars(new_session: NewSession, book_id: int) -> float:
    async with new_session() as session:
        book = await session.get_one(Book, book_id)
        stars = [review.stars for review in book.reviews]
        return sum(stars) / len(stars)
```

In `my_average.py` in this folder, write two repaired versions:

- `average_in_advance` loads the reviews together with the book.
- `average_by_name` fetches the reviews afterwards, by name.

`Book`, `NewSession` and `open_library` come from `lessons.lesson_35_async.library`. Each book there has 5 and 3 stars.

In `test_my_average.py`, test that both give `4.0`. Put this line under your imports, so that pytest can run `async def` tests:

```python
pytestmark = pytest.mark.anyio
```

`open_library(tmp_path)` needs `await`, and it returns two things: the engine and the maker of sessions. End each test with `await engine.dispose()`.

```bash
uv run pytest lessons/lesson_35_async/test_my_average.py
```

## Hard: ten questions at the same time

In `my_many.py`, write `titles(new_session, book_ids) -> list[str]`. It asks for all books at the same time, with `asyncio.gather`, and returns their titles. Each task needs its own session, so you need a small second function for one book.

Test it with the books 1 to 10. The titles must come in the right order.

Then answer: is this a good way to read ten books? How many questions does it send? How would you do it in one? Hint: `Book.id.in_(book_ids)` writes the SQL `IN` of lesson 33.

## Quiz

1. What does `greenlet_spawn has not been called` nearly always mean?
2. Why is `expire_on_commit=False` so important with `AsyncSession`?
3. Why do ten tasks need ten sessions?
4. Does `AsyncSession` make one question faster?
5. When is a normal `Session` in a `def` route the better choice?
