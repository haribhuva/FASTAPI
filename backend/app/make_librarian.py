"""Make a member a librarian. Run: uv run python -m app.make_librarian EMAIL"""

import sys

from sqlalchemy import update
from sqlalchemy.orm import Session

from app.database import make_engine
from app.models import Member
from app.settings import get_settings


def make_librarian(session: Session, email: str) -> bool:
    """Return False if nobody has this email address."""
    promote = update(Member).where(Member.email == email).values(is_librarian=True)
    found = session.execute(promote).rowcount == 1
    session.commit()
    return found


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Give me the email address of one member.")
    engine = make_engine(get_settings().database_address())
    with Session(engine) as session:
        found = make_librarian(session, sys.argv[1])
    engine.dispose()
    print("done" if found else "Nobody has this email address.")
