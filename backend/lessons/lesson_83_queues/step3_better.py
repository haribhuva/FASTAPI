"""Step 3: the queue of our app. Each worker takes another job, and none is lost."""

from datetime import UTC, datetime

from app import jobs
from lessons.lesson_83_queues.library import LetterBox, practice_jobs, work_until_empty

if __name__ == "__main__":
    box = LetterBox()
    jobs.KINDS["letter"] = box.send
    with practice_jobs(20) as new_session:
        work_until_empty(lambda: jobs.work_once(new_session), workers=2)
    print("20 jobs, 2 workers:", box.report())

    box = LetterBox()
    jobs.KINDS["letter"] = box.send
    with practice_jobs(1) as new_session:
        now = datetime.now(UTC)
        with new_session() as db:
            jobs.borrow_job(db, now)  # this worker dies before it has done anything
        print("the next worker finds a job:", jobs.work_once(new_session, now))
        later = now + jobs.BORROWED
        print("five minutes later:", jobs.work_once(new_session, later), box.report())
