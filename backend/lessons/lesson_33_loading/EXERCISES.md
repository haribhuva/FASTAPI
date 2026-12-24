# Lesson 33: Exercises

## Easy: count in your head

How many questions does each part send? There are 20 books.

1. ```python
   for book in session.scalars(select(Book)):
       print(book.title)
   ```
2. ```python
   for book in session.scalars(select(Book)):
       print(book.title, len(book.reviews))
   ```
3. The same as 2, but with `select(Book).options(selectinload(Book.reviews))`
4. The same as 3, but the loop also prints `len(book.loans)`

## Medium: books of a member

In `my_member_page.py` in this folder, write `books_of(session, member_id) -> list[str]`. It returns the titles of all books that this member has, in the order of the loans. It must send **one** question.

In `test_my_member_page.py`, test the answer and the number of questions. `open_library(tmp_path)` gives you a full library, and `listen(engine)` the list of commands. In this library, member 1 has only Book 1. Add two more loans for member 1 in your test, and **commit** them. Only then call `listen`.

```bash
uv run pytest lessons/lesson_33_loading/test_my_member_page.py
```

## Hard: the best books

In `my_best_books.py`, write `best_books(session) -> list[tuple[str, float]]`: the title and the average stars of the ten books with the best average. If two books are equal, the one with the smaller number comes first.

1. Write it first with objects: load the books **with** their reviews, and calculate in Python. `sorted` compares tuples from left to right, and puts the smallest first. A minus sign turns the largest into the smallest.
2. Then write `best_books_quickly`, in which the database calculates. You need `func.avg(Review.stars)`, `.join(Book.reviews)`, `.group_by(Book.id)`, `.order_by(...)` and `.limit(10)`. `.desc()` puts the largest first.
3. Test that both give the same answer, and measure both with `time.perf_counter()`.

In our library, all books have the same reviews. So give a few books an extra review in your test.

## Quiz

1. Where does the name "N+1" come from?
2. How do you recognise it in a log?
3. When do you use `joinedload`, and when `selectinload`?
4. Why can one question be slower than three?
5. A page gives the right answer. How can a test still find an N+1 problem?
