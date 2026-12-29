# Lesson 40: Solutions

## Easy

1. Yes. It only reads.
2. Yes. Afterwards, the title is "Dune", however often you send it.
3. Yes, nothing happens twice: the second try is refused with 409. But the visitor sees an error, although the review was saved.
4. **No.** Each one lends a copy.
5. Yes.
6. **No.** Each one adds 5 more.

## Medium

`my_basket.py`:

```python
from sqlalchemy.orm import Session

from lessons.lesson_39_last_copy.library import Book, Loan


def lend_basket(session: Session, book_ids: list[int], member_id: int) -> bool:
    for book_id in sorted(book_ids):
        book = session.get_one(
            Book, book_id, with_for_update=True, populate_existing=True
        )
        if book.copies == 0:
            session.rollback()  # Books that we have taken already go back.
            return False
        book.copies -= 1
        session.add(Loan(book_id=book_id, member_id=member_id))
        session.flush()
    session.commit()
    return True
```

`test_my_basket.py`:

```python
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from sqlalchemy import Engine, select
from sqlalchemy.orm import Session

from lessons.lesson_39_last_copy.library import Base, Book, Loan
from lessons.lesson_40_idempotency.my_basket import lend_basket


def test_one_member_gets_the_whole_basket(postgres: Engine) -> None:
    Base.metadata.create_all(postgres)
    with Session(postgres) as session:
        session.add_all([Book(title="Dune", copies=1), Book(title="Emma", copies=1)])
        session.commit()

    start = Barrier(2)

    def visit(book_ids: list[int], member_id: int) -> bool:
        with Session(postgres) as session:
            session.connection()
            start.wait()
            return lend_basket(session, book_ids, member_id)

    with ThreadPoolExecutor(2) as pool:
        answers = list(pool.map(visit, [[1, 2], [2, 1]], [1, 2]))
    assert sorted(answers) == [False, True]
    with Session(postgres) as session:
        loans = session.scalars(select(Loan)).all()
        assert len({loan.member_id for loan in loans}) == 1
        assert len(loans) == 2
```

Try it without `sorted`: there is a deadlock. Now remove the `Barrier` too: the test is green, although the code is wrong. That is the nasty thing about such mistakes.

## Hard

3. Both answers are the same, with the same loan number. One copy is gone, not two.
4. 422, with the code `key_used_differently`.
5. The first one takes the last copy of "Emma" (201). The second one gets 409, `no_copy_left`.
6. The visitor's program. Only this program knows whether it repeats an old wish or has a new one. It takes a new key for each new wish, and never for a repeated try.

## Quiz

1. Two or more wait for each other in a circle, so nobody can go on.
2. Whoever waits holds only locks with smaller numbers. So nobody waits for somebody behind them, and there is no circle.
3. The request did not arrive, or the answer got lost.
4. Between looking and adding, somebody else could add the same key.
5. If only one of them were saved, the key would say "done" without a loan, or there would be a loan without its key. Then a repeated try would lend again.
