"""A summary after each review, or only when there are twice as many?"""

from unittest.mock import patch

from sqlalchemy import delete
from sqlalchemy.orm import Session

from app import summaries
from app.ai_budget import ALL, MILLIONTHS_IN_A_CENT, Budget
from app.fake_llm import FakeModel
from app.llm import CarefulModel
from app.models import Member, Review, ReviewSummary
from app.settings import get_settings
from app.summaries import sum_up_reviews
from lessons.lesson_96_budgets.library import Factory, practice_library

WORDS = "A wonderful story, but the middle part was a little too long for me. " * 3


def add_review(db: Session, number: int) -> None:
    db.add(Member(id=number, name=f"M{number}", email=f"{number}@example.com"))
    db.flush()
    db.add(Review(book_id=1, member_id=number, stars=4, comment=WORDS))
    db.commit()


def write_reviews(new_session: Factory, count: int, each_time: bool) -> tuple[int, int]:
    """Return how often the model was asked, and the bill in millionths."""
    model = FakeModel()
    careful = CarefulModel(model)
    with (
        patch.object(summaries, "get_model", lambda: careful),
        patch.object(get_settings(), "ai_cents_for_all", 100_000),
    ):
        for number in range(1, count + 1):
            with new_session() as db:
                add_review(db, number)
                if each_time:  # forget the old one, so the job always asks
                    db.execute(delete(ReviewSummary))
                sum_up_reviews(db, {"book_id": 1})
                db.commit()
    spent = Budget(new_session).spent(ALL).spent_cents
    return len(model.prompts), round(spent * MILLIONTHS_IN_A_CENT)


if __name__ == "__main__":
    for name, each_time in (("each time", True), ("twice as many", False)):
        with practice_library() as new_session:
            asked, bill = write_reviews(new_session, 200, each_time)
        cents = bill / MILLIONTHS_IN_A_CENT
        print(f"{name:14} 200 reviews: asked {asked:3} times, {cents:5.1f} cents")
