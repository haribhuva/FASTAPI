"""Everything about reviews. Their addresses belong to a book."""

from typing import Annotated

from fastapi import APIRouter, Query
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.books import AskedBook
from app.database import Db
from app.errors import AlreadyReviewedError, MemberNotFoundError
from app.models import LARGEST_ID, Member, Review
from app.settings import get_settings

settings = get_settings()
router = APIRouter(prefix="/books/{book_id}/reviews", tags=["reviews"])


class NewReview(BaseModel):
    """What a member may say about a book."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    member_id: Annotated[int, Field(ge=1, le=LARGEST_ID)]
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
def add_review(book: AskedBook, new_review: NewReview, db: Db) -> Review:
    """Review a book. Each member can do this once for each book."""
    if db.get(Member, new_review.member_id) is None:
        raise MemberNotFoundError
    review = Review(book_id=book.id, **new_review.model_dump())
    db.add(review)
    try:
        db.commit()
    except IntegrityError as error:
        raise AlreadyReviewedError from error
    return review
