"""Everything about loans."""

from datetime import date, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.database import Db
from app.errors import (
    BookNotFoundError,
    LoanNotFoundError,
    MemberNotFoundError,
    NoCopyLeftError,
)
from app.members import PublicMember
from app.models import LARGEST_ID, Book, Loan, Member
from app.settings import get_settings

LOAN_TIME = timedelta(days=28)

settings = get_settings()
router = APIRouter(prefix="/loans", tags=["loans"])


class NewLoan(BaseModel):
    """What a librarian must send to lend a book."""

    model_config = ConfigDict(extra="forbid")

    book_id: Annotated[int, Field(ge=1, le=LARGEST_ID)]
    member_id: Annotated[int, Field(ge=1, le=LARGEST_ID)]


class LentBook(BaseModel):
    """The few facts of a book that a loan shows."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str


class PublicLoan(BaseModel):
    """What everybody may see about a loan."""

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
    db: Db,
    limit: Annotated[int, Query(ge=1, le=settings.max_books_per_page)] = 10,
) -> list[Loan]:
    """Show the newest loans, with their books and members."""
    question = (
        select(Loan)
        .options(joinedload(Loan.book), joinedload(Loan.member))
        .order_by(Loan.id.desc())
        .limit(limit)
    )
    return list(db.scalars(question))


@router.post("", status_code=201, response_model=PublicLoan)
def lend(new_loan: NewLoan, db: Db, today: Annotated[date, Depends(get_today)]) -> Loan:
    """Lend a book to a member."""
    book = db.get(Book, new_loan.book_id)
    if book is None:
        raise BookNotFoundError
    member = db.get(Member, new_loan.member_id)
    if member is None:
        raise MemberNotFoundError
    if book.copies == 0:
        raise NoCopyLeftError
    # Known weak point: two requests at once can both see the last copy.
    # Lesson 39 repairs it.
    book.copies -= 1
    loan = Loan(book=book, member=member, due_on=today + LOAN_TIME)
    db.add(loan)
    db.commit()
    return loan


@router.delete("/{loan_id}", status_code=204)
def bring_back(loan_id: Annotated[int, Path(ge=1, le=LARGEST_ID)], db: Db) -> None:
    """The book is on the shelf again."""
    loan = db.get(Loan, loan_id, options=[joinedload(Loan.book)])
    if loan is None:
        raise LoanNotFoundError
    # The database adds the 1, so two returns at once cannot lose a copy.
    loan.book.copies = Book.copies + 1
    db.delete(loan)
    db.commit()
