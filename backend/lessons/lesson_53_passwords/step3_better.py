"""Step 3: a slow hash with salt, and the same work for unknown members."""

from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError

from lessons.lesson_53_passwords.library import PEOPLE

hasher = PasswordHash.recommended()
# Nobody knows a password for this one. It only costs time.
NOBODY = hasher.hash("there is no such member")


def log_in(stored: dict[str, str], email: str, password: str) -> str | None:
    """Return the email address, or None. Never say what exactly was wrong."""
    known = stored.get(email)
    try:
        right, new_hash = hasher.verify_and_update(password, known or NOBODY)
    except UnknownHashError:
        return None
    if known is None or not right:
        return None
    if new_hash is not None:  # the old hash was made with weaker settings
        stored[email] = new_hash
    return email


if __name__ == "__main__":
    stored = {who: hasher.hash(password) for who, password in PEOPLE.items()}
    for who in ("ben@example.com", "chitra@example.com"):
        print(stored[who])
    print("wrong:  ", log_in(stored, "ben@example.com", "dragon124"))
    print("right:  ", log_in(stored, "ben@example.com", "dragon123"))
    print("unknown:", log_in(stored, "nobody@example.com", "dragon123"))
