"""Make a member a librarian, or take the right away again.

uv run python -m app.make_librarian EMAIL
uv run python -m app.make_librarian --remove EMAIL
"""

import argparse

from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session

from app.database import make_engine
from app.models import LoginSession, Member
from app.request_facts import set_up_logs
from app.security_log import security_log
from app.settings import get_settings


def find(session: Session, email: str) -> Member | None:
    return session.scalar(select(Member).where(Member.email == email.lower()))


def make_librarian(session: Session, email: str) -> bool:
    """Return False if nobody has this email address."""
    return change(session, email, is_librarian=True)


def remove_librarian(session: Session, email: str) -> bool:
    """Take the right away, and end all logins. Perhaps a stranger has one of them."""
    return change(session, email, is_librarian=False)


def change(session: Session, email: str, is_librarian: bool) -> bool:
    command = (
        update(Member)
        .where(Member.email == email.lower())
        .values(is_librarian=is_librarian)
        .returning(Member.id)
    )
    member_id = session.scalar(command)
    if member_id is not None and not is_librarian:
        session.execute(delete(LoginSession).where(LoginSession.member_id == member_id))
    session.commit()
    if member_id is None:
        return False
    security_log.note(
        "became_librarian" if is_librarian else "no_librarian_now", member_id
    )
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description="Librarians may change everything")
    parser.add_argument("email")
    parser.add_argument("--remove", action="store_true", help="take the right away")
    wanted = parser.parse_args()
    set_up_logs()
    engine = make_engine(get_settings().database_address())
    with Session(engine) as session:
        member = find(session, wanted.email)
        if member is None:
            raise SystemExit("Nobody has this email address.")
        # Anybody can join with any address. So ask the person for their number (GET
        # /me), and compare (lesson 101).
        print(f"This is member number {member.id}, with the name {member.name!r}.")
        if input("Is this the right person? Type yes: ").strip().lower() != "yes":
            raise SystemExit("Nothing has changed.")
        (remove_librarian if wanted.remove else make_librarian)(session, wanted.email)
    engine.dispose()
    print("done")


if __name__ == "__main__":
    main()
