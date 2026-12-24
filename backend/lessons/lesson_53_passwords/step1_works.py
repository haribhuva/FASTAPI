"""Step 1: who are you, and what may you do? Two different questions."""

from lessons.lesson_53_passwords.library import PEOPLE

LIBRARIANS = {"dev@example.com"}


def log_in(email: str, password: str) -> str | None:
    """Who are you? Return the email address if the password is right."""
    return email if PEOPLE.get(email) == password else None


def may_delete_books(email: str) -> bool:
    """What may you do?"""
    return email in LIBRARIANS


if __name__ == "__main__":
    print("wrong password:", log_in("asha@example.com", "guess"))
    who = log_in("asha@example.com", "Summer2026!")
    print("right password:", who, "- may delete books:", may_delete_books(who))
