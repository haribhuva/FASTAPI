"""Step 2: DO NOT USE IN PRODUCTION. Two workers take the same job."""

import warnings

from sqlalchemy.exc import SAWarning

from lessons.lesson_83_queues.library import LetterBox, practice_jobs, work_until_empty
from lessons.lesson_83_queues.step1_works import simple_work_once

if __name__ == "__main__":
    # SQLAlchemy notices that a row was already gone. That is exactly our mistake.
    warnings.simplefilter("ignore", SAWarning)
    box = LetterBox()
    with practice_jobs(20) as new_session:
        work_until_empty(lambda: simple_work_once(new_session, box), workers=2)
    print("20 jobs, 2 workers:", box.report())
