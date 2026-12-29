"""Everything about loans."""

from datetime import date, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, Header, Path, Query
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import delete, func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import joinedload

from app.database import Db, rows_changed
from app.errors import (
    BookNotFoundError,
    HasBookAlreadyError,
    KeyUsedDifferentlyError,
    LoanNotFoundError,
    MemberNotFoundError,
    NoCopyLeftError,
    NotAllowedError,
    TooManyLoansError,
)
from app.jobs import add_job
from app.login import CurrentMember, Librarian
from app.members import PublicMember
from app.models import LARGEST_ID, Book, JobFacts, LendingKey, Loan, Member
from app.security_log import security_log
from app.settings import get_settings

LOAN_TIME = timedelta(days=28)

settings = get_settings()
router = APIRouter(prefix="/loans", tags=["loans"])


class NewLoan(BaseModel):
    """What somebody must send to lend or borrow a book."""

    model_config = ConfigDict(extra="forbid")

    book_id: Annotated[int, Field(ge=1, le=LARGEST_ID)]
    member_id: Annotated[int, Field(ge=1, le=LARGEST_ID)]


class LentBook(BaseModel):
    """The few facts of a book that a loan shows."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str


class PublicLoan(BaseModel):
    """What its member and the librarians may see about a loan."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    due_on: date
    book: LentBook
    member: PublicMember


def get_today() -> date:
    """A dependency, so that a test can choose the day."""
    return date.today()


@router.get("", response_model=list[PublicLoan])
def list_loans(
    me: CurrentMember,
    db: Db,
    limit: Annotated[int, Query(ge=1, le=settings.max_books_per_page)] = 10,
    before: Annotated[int, Query(ge=1, le=LARGEST_ID)] = LARGEST_ID,
) -> list[Loan]:
    """Show the newest loans, with their books and members.

    Librarians see all loans. Members see only their own.

    For the next page, send the number of the last loan as "before" (lesson 44).
    """
    question = (
        select(Loan)
        .options(joinedload(Loan.book), joinedload(Loan.member))
        .where(Loan.id < before)
        .order_by(Loan.id.desc())
        .limit(limit)
    )
    if not me.is_librarian:
        question = question.where(Loan.member_id == me.id)
    return list(db.scalars(question))


def reserve_key(db: Db, key: str, new_loan: NewLoan) -> LendingKey | PublicLoan:
    """Take the key for this request, or give back the answer that it had before."""
    lending_key = LendingKey(key=key, **new_loan.model_dump())
    db.add(lending_key)
    try:
        # If another request with this key is working now, we wait here for its end.
        db.flush()
    except IntegrityError:
        db.rollback()
    else:
        return lending_key
    earlier = db.get_one(LendingKey, key)
    if (earlier.book_id, earlier.member_id) != (new_loan.book_id, new_loan.member_id):
        raise KeyUsedDifferentlyError
    return PublicLoan.model_validate(earlier.answer)


def check_fair_share(db: Db, book: Book, member: Member) -> None:
    """One member must not empty the shelves (lesson 64)."""
    mine = select(func.count()).select_from(Loan).where(Loan.member_id == member.id)
    if db.scalar(mine.where(Loan.book_id == book.id)):
        raise HasBookAlreadyError
    if (db.scalar(mine) or 0) >= settings.max_loans_per_member:
        raise TooManyLoansError


@router.post("", status_code=201, response_model=PublicLoan)
def lend(
    new_loan: NewLoan,
    db: Db,
    today: Annotated[date, Depends(get_today)],
    me: CurrentMember,
    idempotency_key: Annotated[str | None, Header(min_length=8, max_length=80)] = None,
) -> PublicLoan:
    """Lend a book to a member. The same Idempotency-Key never lends twice.

    Librarians lend to everybody. Members borrow only for themselves.
    """
    if not me.is_librarian and new_loan.member_id != me.id:
        security_log.note("not_allowed", me.id)
        raise NotAllowedError
    lending_key: LendingKey | None = None
    if idempotency_key is not None:
        # Two members may choose the same key without seeing each other's answer.
        reserved = reserve_key(db, f"{me.id}:{idempotency_key}", new_loan)
        if isinstance(reserved, PublicLoan):
            return reserved
        lending_key = reserved
    book = db.get(Book, new_loan.book_id)
    if book is None:
        raise BookNotFoundError
    # Lock the member. Otherwise two requests could both count one loan too few.
    member = db.get(Member, new_loan.member_id, with_for_update=True)
    if member is None:
        raise MemberNotFoundError
    check_fair_share(db, book, member)
    # Look and subtract in one step, so that nobody can come in between (lesson 39).
    take_one = (
        update(Book)
        .where(Book.id == book.id, Book.copies > 0)
        .values(copies=Book.copies - 1)
    )
    if rows_changed(db, take_one) == 0:
        raise NoCopyLeftError
    loan = Loan(book=book, member=member, due_on=today + LOAN_TIME)
    db.add(loan)
    db.flush()
    answer = PublicLoan.model_validate(loan)
    if lending_key is not None:
        lending_key.answer = answer.model_dump(mode="json")
    letter: JobFacts = {
        "member_id": member.id,
        "book_id": book.id,
        "due_on": str(loan.due_on),
    }
    add_job(db, "loan_letter", letter)
    # The key, the loan and the job are saved together. After an error, all are gone,
    # so the visitor may use the same key again.
    db.commit()
    return answer


@router.delete("/{loan_id}", status_code=204)
def bring_back(
    loan_id: Annotated[int, Path(ge=1, le=LARGEST_ID)], db: Db, librarian: Librarian
) -> None:
    """The book is on the shelf again. Only a librarian can say so."""
    book_id = db.scalar(select(Loan.book_id).where(Loan.id == loan_id))
    if book_id is None:
        raise LoanNotFoundError
    # First the book, then the loan. Everybody locks in this order (lesson 40).
    one_more = update(Book).where(Book.id == book_id).values(copies=Book.copies + 1)
    db.execute(one_more)
    # Only one request can really delete the loan. For all others, we stop here,
    # and without a commit, their extra copy disappears again.
    if rows_changed(db, delete(Loan).where(Loan.id == loan_id)) == 0:
        raise LoanNotFoundError
    db.commit()
