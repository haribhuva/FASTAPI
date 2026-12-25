"""Work for later, written down in the database (lesson 83)."""

import logging
import random
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session, sessionmaker

from app.models import Job, Member

logger = logging.getLogger("library.jobs")

Facts = dict[str, Any]

MOST_TRIES = 5
# A worker borrows a job for so long. If it dies, another one may have the job then.
# No job may take longer, or two workers do it.
BORROWED = timedelta(minutes=5)
FIRST_PAUSE = 30  # seconds. It doubles after each failure (lesson 74)


def add_job(db: Session, kind: str, facts: Facts) -> None:
    """Write a job down. The caller commits it, together with the reason for it."""
    db.add(Job(kind=kind, facts=facts, tries=0, run_at=datetime.now(UTC)))


def borrow_job(db: Session, now: datetime) -> Job | None:
    """Take the oldest job that may run now, and count the try before the work.

    So a job that kills its worker does not come back for ever.
    """
    question = (
        select(Job)
        .where(Job.run_at <= now, Job.tries < MOST_TRIES)
        .order_by(Job.run_at, Job.id)
        .limit(1)
        # Another worker is just taking this one? Then do not wait, take the next.
        .with_for_update(skip_locked=True)
    )
    job = db.scalar(question)
    if job is not None:
        job.tries += 1
        job.run_at = now + BORROWED
    db.commit()
    return job


def write_loan_letter(db: Session, facts: Facts) -> None:
    """Tell a member when the book must be back.

    We have no mail service yet, so there is only a line in the log. It does not
    say which book: what people read is private (lesson 67).
    """
    member = db.get(Member, facts["member_id"])
    if member is None:
        return
    logger.info("letter for member=%s, due on %s", member.id, facts["due_on"])


KINDS: dict[str, Callable[[Session, Facts], None]] = {"loan_letter": write_loan_letter}


def pause_after(tries: int) -> timedelta:
    """Longer and longer, and never the same for all."""
    longest = FIRST_PAUSE * 2 ** (tries - 1)
    return timedelta(seconds=random.uniform(longest / 2, longest))


def work_once(new_session: sessionmaker[Session], now: datetime | None = None) -> bool:
    """Do one job. Return False if there is nothing to do."""
    now = now or datetime.now(UTC)
    with new_session() as db:
        job = borrow_job(db, now)
        if job is None:
            return False
        # Only if it is still our try. Perhaps we were too slow, and it was lent again.
        ours = (Job.id == job.id, Job.tries == job.tries)
        try:
            KINDS[job.kind](db, job.facts)
            db.execute(delete(Job).where(*ours))
            db.commit()
        except Exception as error:
            # Whatever went wrong, it must not stop the worker.
            db.rollback()
            what = type(error).__name__
            logger.warning("job %s: try %s: %s", job.id, job.tries, what)
            if job.tries == MOST_TRIES:
                logger.error("job %s: given up. Somebody must look at it", job.id)
            later = now + pause_after(job.tries)
            db.execute(update(Job).where(*ours).values(run_at=later))
            db.commit()
    return True
