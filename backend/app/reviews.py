"""Everything about reviews. Their addresses belong to a book."""

from typing import Annotated

from fastapi import APIRouter, Path, Query
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import delete, select
from sqlalchemy.exc import IntegrityError

from app.books import BEST_BOOKS, AskedBook
from app.cache import AppCache
from app.database import Db
from app.errors import (
    AlreadyReviewedError,
    NoSummaryError,
    NotAllowedError,
    ReviewNotFoundError,
)
from app.jobs import add_job
from app.login import CurrentMember
from app.models import LARGEST_ID, Review, ReviewSummary
from app.security_log import security_log
from app.settings import get_settings
from app.summaries import WhatReadersThink

settings = get_settings()
router = APIRouter(prefix="/books/{book_id}/reviews", tags=["reviews"])


class NewReview(BaseModel):
    """What a member may say about a book."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    stars: Annotated[int, Field(ge=1, le=5)]
    comment: Annotated[str, Field(max_length=2_000)] = ""


class PublicReview(BaseModel):
    """What everybody may see about a review."""

    model_config = ConfigDict(from_attributes=True)

    member_id: int
    stars: int
    comment: str


@router.get("", response_model=list[PublicReview])
def list_reviews(
    book: AskedBook,
    db: Db,
    limit: Annotated[int, Query(ge=1, le=settings.max_books_per_page)] = 10,
) -> list[Review]:
    """Show the reviews of one book."""
    question = select(Review).where(Review.book_id == book.id)
    return list(db.scalars(question.order_by(Review.member_id).limit(limit)))


@router.post("", status_code=201, response_model=PublicReview)
def add_review(
    me: CurrentMember,
    book: AskedBook,
    new_review: NewReview,
    db: Db,
    cache: AppCache,
) -> Review:
    """Review a book. Each member can do this once for each book."""
    # The session says who is writing. A visitor cannot write in another name.
    review = Review(book_id=book.id, member_id=me.id, **new_review.model_dump())
    db.add(review)
    # The worker decides whether it is time for a new summary (lesson 96).
    add_job(db, "sum_up_reviews", {"book_id": book.id})
    try:
        db.commit()
    except IntegrityError as error:
        raise AlreadyReviewedError from error
    cache.forget(BEST_BOOKS)
    return review


@router.delete("/{member_id}", status_code=204)
def delete_review(
    me: CurrentMember,
    book: AskedBook,
    member_id: Annotated[int, Path(ge=1, le=LARGEST_ID)],
    db: Db,
    cache: AppCache,
) -> None:
    """Take a review away. Members may do it with their own, and librarians with all."""
    if me.id != member_id and not me.is_librarian:
        security_log.note("not_allowed", me.id)
        raise NotAllowedError
    review = db.get(Review, (book.id, member_id))
    if review is None:
        raise ReviewNotFoundError
    db.delete(review)
    # The summary may repeat what must go. So it goes too, and is written once more.
    db.execute(delete(ReviewSummary).where(ReviewSummary.book_id == book.id))
    add_job(db, "sum_up_reviews", {"book_id": book.id})
    db.commit()
    cache.forget(BEST_BOOKS)


class PublicSummary(WhatReadersThink):
    """The page should say that an AI wrote this."""

    reviews: int


@router.get("/summary", response_model=PublicSummary)
def show_summary(book: AskedBook, db: Db) -> PublicSummary:
    """What readers think, in a few words. It is ready, so nobody waits for the AI."""
    summary = db.get(ReviewSummary, book.id)
    if summary is None:
        raise NoSummaryError
    return PublicSummary.model_validate({**summary.facts, "reviews": summary.reviews})
