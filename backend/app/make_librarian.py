"""Make a member a librarian. Run: uv run python -m app.make_librarian EMAIL"""

import sys

from sqlalchemy import update
from sqlalchemy.orm import Session

from app.database import make_engine
from app.models import Member
from app.request_facts import set_up_logs
from app.security_log import security_log
from app.settings import get_settings


def make_librarian(session: Session, email: str) -> bool:
    """Return False if nobody has this email address."""
    promote = (
        update(Member)
        .where(Member.email == email.lower())
        .values(is_librarian=True)
        .returning(Member.id)
    )
    member_id = session.scalar(promote)
    session.commit()
    if member_id is None:
        return False
    security_log.note("became_librarian", member_id)
    return True


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Give me the email address of one member.")
    set_up_logs()
    engine = make_engine(get_settings().database_address())
    with Session(engine) as session:
        found = make_librarian(session, sys.argv[1])
    engine.dispose()
    print("done" if found else "Nobody has this email address.")
