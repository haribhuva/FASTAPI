"""Step 2: DO NOT USE IN PRODUCTION. Guessing, and a "solution" that is a weapon."""

from collections import Counter

from lessons.lesson_65_login_guessing import step1_works
from lessons.lesson_65_login_guessing.library import COMMON, LogIn, is_right


def guess(log_in: LogIn, email: str, address: str = "6.6.6.6") -> str | None:
    """Try one common password after the other, one each second."""
    for second, password in enumerate(COMMON):
        if log_in(email, password, address, second) == "welcome":
            return password
    return None


wrong = Counter()


def log_in_with_lock(email: str, password: str, address: str, now: float) -> str:
    """The mistake: after five wrong tries, the account is closed for everybody."""
    if wrong[email] >= 5:
        return "locked"
    if is_right(email, password):
        return "welcome"
    wrong[email] += 1
    return "wrong"


if __name__ == "__main__":
    print("Asha's password:", guess(step1_works.log_in, "asha@example.com"))
    print("Ben's password: ", guess(step1_works.log_in, "ben@example.com"))
    print("With a lock, Asha's password:", guess(log_in_with_lock, "asha@example.com"))
    guess(log_in_with_lock, "ben@example.com")
    ben = log_in_with_lock("ben@example.com", "a quiet reading room", "10.0.0.1", 60)
    print("Ben himself, with the right password:", ben)
