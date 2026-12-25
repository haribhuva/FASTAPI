"""Step 3: the assistant of the app, with its own small desk for each member."""

from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date

from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.add_examples import add_examples
from app.ai_budget import Budget, PayingModel
from app.assistant import Desk, Help, help_member
from app.database import Base, make_engine
from app.fake_llm import FakeModel
from app.llm import CarefulModel
from app.meaning import FakeEmbedder
from app.models import Loan, Member
from app.read_books import read_all

Factory = sessionmaker[Session]


@contextmanager
def practice_library() -> Iterator[Factory]:
    """Three books. Asha (1) has Dune, and Ben (2) has Emma."""
    engine = make_engine("sqlite://", poolclass=StaticPool)
    Base.metadata.create_all(engine)
    new_session = sessionmaker(engine, expire_on_commit=False)
    with new_session() as db:
        add_examples(db)
        for number, name in enumerate(("Asha", "Ben"), start=1):
            db.add(Member(id=number, name=name, email=f"{name}@example.com"))
            loan = Loan(book_id=number, member_id=number, due_on=date(2026, 3, 29))
            db.add(loan)
        db.commit()
        read_all(db)
    yield new_session
    engine.dispose()


def ask(new_session: Factory, model: FakeModel, member_id: int, question: str) -> Help:
    with new_session() as db:
        desk = Desk(db, FakeEmbedder(), member_id)
        paying = PayingModel(CarefulModel(model), Budget(new_session), member_id)
        return help_member(question, paying, desk)


if __name__ == "__main__":
    with practice_library() as new_session:
        for question in (
            "When must I bring my books back?",
            "I want to borrow a book about an orphan in India",
        ):
            answer = ask(new_session, FakeModel(), 1, question)
            print(answer.steps, answer.suggestions)
