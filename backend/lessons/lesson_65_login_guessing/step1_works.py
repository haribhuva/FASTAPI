"""Step 1: a login that answers "right" or "wrong"."""

from lessons.lesson_65_login_guessing.library import is_right


def log_in(email: str, password: str, address: str, now: float) -> str:
    return "welcome" if is_right(email, password) else "wrong"


if __name__ == "__main__":
    print(log_in("ben@example.com", "a quiet reading room", "10.0.0.1", now=0))
    print(log_in("ben@example.com", "a quiet dining room", "10.0.0.1", now=5))
