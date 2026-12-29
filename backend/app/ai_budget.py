"""How much money the AI may spend: each member, and all together (lesson 96)."""

from collections.abc import Callable, Generator, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from typing import Annotated

from fastapi import Depends
from pydantic import BaseModel
from sqlalchemy import select, update
from sqlalchemy.dialects import postgresql, sqlite
from sqlalchemy.orm import Session, sessionmaker

from app.database import NewSession, rows_changed
from app.errors import AiNotReadyError, BudgetSpentError
from app.llm import MORE_TRIES, CarefulModel, Prompt, Reply
from app.models import AiSpending
from app.settings import get_settings

ALL = 0  # the "member" who stands for everybody together
MILLIONTHS_IN_A_CENT = 10_000


class SpentToday(BaseModel):
    """What a member may see about their own use."""

    spent_cents: float
    most_cents: int


def limit_of(member_id: int) -> int:
    settings = get_settings()
    each, all_together = settings.ai_cents_per_member, settings.ai_cents_for_all
    return (all_together if member_id == ALL else each) * MILLIONTHS_IN_A_CENT


def until_midnight(now: datetime) -> float:
    tomorrow = (now + timedelta(days=1)).replace(
        hour=0, minute=0, second=0, microsecond=0
    )
    return (tomorrow - now).total_seconds()


@dataclass
class Bill:
    """What we know about one question so far."""

    began: bool = False  # has the first piece of the answer arrived?
    reply: Reply | None = None


class Budget:
    """First put the highest possible price aside. Afterwards, pay the real one.

    If we only looked before, and paid after, then a hundred questions at the same
    time would all see an empty bill.
    """

    def __init__(
        self,
        new_session: sessionmaker[Session],
        clock: Callable[[], datetime] = lambda: datetime.now(UTC),
    ) -> None:
        self.new_session = new_session
        self.clock = clock

    def add(self, db: Session, member_id: int, millionths: int, limit: int) -> bool:
        """Add it to the bill, but only if the bill stays below the limit."""
        names = {"day": self.clock().date(), "member_id": member_id}
        insert = (
            postgresql.insert
            if db.get_bind().dialect.name == "postgresql"
            else sqlite.insert
        )
        db.execute(
            insert(AiSpending).values(millionths=0, **names).on_conflict_do_nothing()
        )
        # Look and add in one step, so that nobody can come in between (lesson 39).
        bill = (
            update(AiSpending)
            .filter_by(**names)
            .where(AiSpending.millionths + millionths <= limit)
            .values(millionths=AiSpending.millionths + millionths)
        )
        return rows_changed(db, bill) == 1

    def put_aside(self, member_id: int, millionths: int) -> None:
        with self.new_session() as db:
            # Everybody locks in this order: first the member, then all (lesson 40).
            for who in dict.fromkeys((member_id, ALL)):
                if not self.add(db, who, millionths, limit_of(who)):
                    raise BudgetSpentError(until_midnight(self.clock()))
            db.commit()

    def correct(self, member_id: int, day: date, millionths: int) -> None:
        """Take back what was too much. The day is the one of the question."""
        with self.new_session() as db:
            for who in dict.fromkeys((member_id, ALL)):
                db.execute(
                    update(AiSpending)
                    .filter_by(day=day, member_id=who)
                    .values(millionths=AiSpending.millionths + millionths)
                )
            db.commit()

    @contextmanager
    def pay(
        self, member_id: int, model: CarefulModel, prompt: Prompt
    ) -> Iterator[Bill]:
        """Use it around a question, and tell the bill what came back.

        If nothing came back, the money goes back, too. If the answer broke off in the
        middle, we do not know what the provider has counted. Then the highest price
        stays on the bill. After a time limit it is the same, for each try.
        """
        aside = model.most_cost(prompt)
        day = self.clock().date()
        self.put_aside(member_id, aside)
        bill = Bill()
        try:
            yield bill
        except AiNotReadyError as error:
            if error.maybe_paid and not bill.began:
                bill.began = True
                self.correct(member_id, day, aside * MORE_TRIES)
            raise
        finally:
            if bill.reply is not None:
                real = model.cost(bill.reply.tokens_in, bill.reply.tokens_out)
                self.correct(member_id, day, real - aside)
            elif not bill.began:
                self.correct(member_id, day, -aside)

    def spent(self, member_id: int) -> SpentToday:
        today = AiSpending.day == self.clock().date()
        mine = AiSpending.member_id == member_id
        with self.new_session() as db:
            bill = db.scalar(select(AiSpending.millionths).where(today, mine)) or 0
        return SpentToday(
            spent_cents=round(bill / MILLIONTHS_IN_A_CENT, 4),
            most_cents=limit_of(member_id) // MILLIONTHS_IN_A_CENT,
        )


def get_budget(new_session: NewSession) -> Budget:
    return Budget(new_session)


AppBudget = Annotated[Budget, Depends(get_budget)]


class PayingModel:
    """The model, but every question lands on the bill of one member."""

    def __init__(self, model: CarefulModel, budget: Budget, member_id: int) -> None:
        self.model = model
        self.budget = budget
        self.member_id = member_id

    def answer(self, prompt: Prompt) -> Reply:
        with self.budget.pay(self.member_id, self.model, prompt) as bill:
            bill.reply = self.model.answer(prompt)
        return bill.reply

    def stream(self, prompt: Prompt) -> Generator[str | Reply]:
        with self.budget.pay(self.member_id, self.model, prompt) as bill:
            for piece in self.model.stream(prompt):
                bill.began = True
                if isinstance(piece, Reply):
                    bill.reply = piece
                yield piece
