# Lesson 33: Solutions

## Easy

1. One. The titles came with the books.
2. 21: one for the books, and one for the reviews of each book.
3. Two: the books, and the reviews of all of them.
4. 22: the two from before, and one for the loans of each book. You have only repaired half of it.

## Medium

`my_member_page.py`:

```python
from sqlalchemy import select
from sqlalchemy.orm import Session

from lessons.lesson_33_loading.library import Book, Loan


def books_of(session: Session, member_id: int) -> list[str]:
    question = (
        select(Book.title)
        .join(Book.loans)
        .where(Loan.member_id == member_id)
        .order_by(Loan.id)
    )
    return list(session.scalars(question))
```

`test_my_member_page.py`:

```python
from pathlib import Path

from sqlalchemy.orm import Session

from lessons.lesson_33_loading.library import Loan, listen, open_library
from lessons.lesson_33_loading.my_member_page import books_of


def test_one_question_for_all_books(tmp_path: Path) -> None:
    engine = open_library(tmp_path)
    with Session(engine) as session:
        session.add(Loan(member_id=1, book_id=5))
        session.add(Loan(member_id=1, book_id=3))
        session.commit()
        commands = listen(engine)
        assert books_of(session, 1) == ["Book 1", "Book 5", "Book 3"]
        assert len(commands) == 1
    engine.dispose()
```

`.join(Book.loans)` joins along the relationship, so you do not have to write the condition. You can also load the loans with `joinedload(Loan.book)`, and read `loan.book.title`. That is one question too, but it makes objects that nobody needs.

## Hard

`my_best_books.py`:

```python
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from lessons.lesson_33_loading.library import Book, Review


def best_books(session: Session) -> list[tuple[str, float]]:
    question = select(Book).options(selectinload(Book.reviews))
    averages = []
    for book in session.scalars(question):
        if book.reviews:
            stars = [review.stars for review in book.reviews]
            averages.append((-sum(stars) / len(stars), book.id, book.title))
    return [(title, -average) for average, _, title in sorted(averages)[:10]]


def best_books_quickly(session: Session) -> list[tuple[str, float]]:
    average = func.avg(Review.stars)
    question = (
        select(Book.title, average)
        .join(Book.reviews)
        .group_by(Book.id)
        .order_by(average.desc(), Book.id)
        .limit(10)
    )
    return [(title, stars) for title, stars in session.execute(question)]
```

`test_my_best_books.py`:

```python
import time
from pathlib import Path

from sqlalchemy.orm import Session

from lessons.lesson_33_loading.library import Review, open_library
from lessons.lesson_33_loading.my_best_books import best_books, best_books_quickly


def test_both_ways_agree(tmp_path: Path) -> None:
    engine = open_library(tmp_path)
    with Session(engine) as session:
        for book_id in (7, 9):
            session.add(Review(book_id=book_id, stars=5))
        session.commit()
        for work in (best_books, best_books_quickly):
            start = time.perf_counter()
            answer = work(session)
            print(work.__name__, (time.perf_counter() - start) * 1_000, "ms")
            assert answer[0][0] == "Book 7"
            assert answer[1][0] == "Book 9"
        assert best_books(session) == best_books_quickly(session)
    engine.dispose()
```

`-s` shows what a test prints: `uv run pytest -s lessons/lesson_33_loading/test_my_best_books.py`. The database is much faster here, because 2,000 reviews never travel to Python.

The minus sign in `best_books` is a small trick: `sorted` puts the smallest first, and the smallest negative number belongs to the largest average.

## Quiz

1. One question for the list, and N more, one for each of its N entries.
2. The same question again and again, with another number each time.
3. `joinedload` for one thing, such as the book of a loan. `selectinload` for a list, such as the reviews of a book.
4. A join of two lists puts each entry of the first next to each entry of the second. Many repeated rows must be sent and read.
5. It counts the questions, and compares that with a fixed number.
