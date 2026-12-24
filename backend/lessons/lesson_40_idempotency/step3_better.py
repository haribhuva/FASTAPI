"""Step 3: always lock in the same order, and give each wish a key."""

from concurrent.futures import ThreadPoolExecutor

from sqlalchemy import Engine, String
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Mapped, Session, mapped_column

from app.practice_database import practice_database
from lessons.lesson_39_last_copy.library import Base, Book, Loan, count, fill
from lessons.lesson_40_idempotency.step1_works import copies, make_two_books


class LendingKey(Base):
    """One row for each wish that was fulfilled."""

    __tablename__ = "lending_keys"

    key: Mapped[str] = mapped_column(String(100), primary_key=True)
    answer: Mapped[bool | None]


def move_in_order(session: Session, source: int, target: int) -> None:
    # Everybody locks the smaller number first. So nobody can wait in a circle.
    books = {
        book_id: session.get_one(
            Book, book_id, with_for_update=True, populate_existing=True
        )
        for book_id in sorted([source, target])
    }
    books[source].copies -= 1
    books[target].copies += 1
    session.commit()


def lend_once(session: Session, key: str, book_id: int, member_id: int) -> bool:
    """Lend a copy. With the same key, only the first call lends."""
    wish = LendingKey(key=key)
    session.add(wish)
    try:
        session.flush()  # The primary key allows each key only once.
    except IntegrityError:
        session.rollback()
        return session.get_one(LendingKey, key).answer
    book = session.get_one(Book, book_id, with_for_update=True, populate_existing=True)
    if book.copies == 0:
        session.rollback()  # The key goes too, so the wish may be tried again.
        return False
    book.copies -= 1
    session.add(Loan(book_id=book_id, member_id=member_id))
    wish.answer = True
    session.commit()  # The key, the answer and the loan are saved together.
    return True


def opposite_ways_in_order(engine: Engine, times: int) -> None:
    def often(source: int, target: int) -> None:
        for _ in range(times):
            with Session(engine) as session:
                move_in_order(session, source, target)

    with ThreadPoolExecutor(2) as pool:
        list(pool.map(often, [1, 2], [2, 1]))


if __name__ == "__main__":
    with practice_database() as engine:
        with Session(engine) as session:
            make_two_books(session)
            opposite_ways_in_order(engine, times=50)
            print("Dune and Emma after 100 moves:", copies(session))
    with practice_database() as engine:
        fill(engine, copies=5)
        for _ in range(2):
            with Session(engine) as session:
                print("lent:", lend_once(session, "asha-monday-1", 1, member_id=1))
        print("copies and loans:", count(engine))
