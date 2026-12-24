"""Step 2: DO NOT USE IN PRODUCTION. A stolen ticket works for a month."""

from sqlalchemy.orm import Session

from lessons.lesson_55_refresh.library import in_memory, who
from lessons.lesson_55_refresh.step1_works import log_in, refresh_simply

if __name__ == "__main__":
    with Session(in_memory()) as session:
        access, refresh = log_in(session, member_id=1)
        stolen = refresh  # a thief copies it from Asha's laptop
        for day in (1, 10, 29):
            asha = who(refresh_simply(session, refresh))
            thief = who(refresh_simply(session, stolen))
            print(f"day {day:2}: Asha gets a paper for {asha}, the thief for {thief}")
        print("Did anybody notice? No.")
