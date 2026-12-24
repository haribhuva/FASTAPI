"""Step 3: slow down the attacker, not the owner. And refuse bad passwords."""

from app.limits import Buckets
from lessons.lesson_65_login_guessing.library import COMMON, is_right
from lessons.lesson_65_login_guessing.step2_breaks import guess


class Guard:
    def __init__(self) -> None:
        self.now = 0.0
        # One address against one account: 5 tries, and then one each minute.
        self.pairs = Buckets(5, 1 / 60, clock=lambda: self.now)
        # One address against all accounts together: 20 tries, then one in 10 seconds.
        self.addresses = Buckets(20, 1 / 10, clock=lambda: self.now)

    def log_in(self, email: str, password: str, address: str, now: float) -> str:
        self.now = now
        pair = f"{address} {email}"
        # Take the tokens before the check. Else, 100 requests at once all slip through.
        if self.pairs.wait_for(pair) > 0 or self.addresses.wait_for(address) > 0:
            return "please wait"
        if not is_right(email, password):
            return "wrong"
        self.pairs.refill(pair)  # a full bucket again
        self.addresses.give_back(address)  # only this one token
        return "welcome"


EASY_WORDS = ("password", "library", "qwerty", "letmein", "iloveyou", "admin", "123")


def is_too_easy(password: str, email: str) -> bool:
    """What is left if we take away what everybody would guess?"""
    rest = password.casefold()
    repeats = rest in (rest + rest)[1:-1]
    if rest in COMMON or repeats or len(set(rest)) < 5:
        return True
    for word in (*EASY_WORDS, email.split("@")[0].casefold()):
        if len(word) >= 3:
            rest = rest.replace(word, "")
    return len(rest) < 8


if __name__ == "__main__":
    guard = Guard()
    print("Asha's password:", guess(guard.log_in, "asha@example.com"))
    print("Ben's password: ", guess(guard.log_in, "ben@example.com"))
    ben = guard.log_in("ben@example.com", "a quiet reading room", "10.0.0.1", 60)
    print("Ben himself, with the right password:", ben)
    for password in ("passwordpassword", "asha-library-2026", "a quiet reading room"):
        print(f"{password!r} is too easy:", is_too_easy(password, "asha@example.com"))
    print("Tries in one day, with 10 requests each second:", 10 * 86_400)
    print("Tries in one day, for one address and account: ", 5 + 86_400 // 60)
