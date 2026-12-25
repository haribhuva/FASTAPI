"""Step 1: a table is a queue. With one worker, this is all you need."""

from sqlalchemy import select

from app.models import Job
from lessons.lesson_83_queues.library import (
    Factory,
    LetterBox,
    practice_jobs,
    work_until_empty,
)


def simple_work_once(new_session: Factory, box: LetterBox) -> bool:
    with new_session() as db:
        job = db.scalar(select(Job).order_by(Job.id).limit(1))
        if job is None:
            return False
        box.send(db, job.facts)
        db.delete(job)
        db.commit()
        return True


if __name__ == "__main__":
    box = LetterBox()
    with practice_jobs(20) as new_session:
        work_until_empty(lambda: simple_work_once(new_session, box), workers=1)
    print("20 jobs, 1 worker:", box.report())
