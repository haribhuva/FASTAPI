"""Step 2: DO NOT USE IN PRODUCTION. Three home-made secrets, and how they fall."""

import random
from base64 import b64decode, b64encode

from lessons.lesson_62_crypto.step1_works import hide, mix, show

KEY = b"tiger"


def protect(text: str) -> str:
    return hide(text, KEY)


def reveal(hidden: str) -> str:
    return show(hidden, KEY)


def find_key(hidden: str, beginning: str) -> bytes:
    """Every number begins with "phone: ". That is enough to calculate the key."""
    return mix(b64decode(hidden)[: len(beginning)], beginning.encode())


def make_code(seed: int) -> str:
    """The mistake: random is made for games. Its values can be calculated."""
    return str(random.Random(seed).randrange(10**6))  # noqa: S311


def guess_code(second: int) -> set[str]:
    """The attacker knows roughly when the code was made."""
    return {make_code(second - ago) for ago in range(60)}


if __name__ == "__main__":
    hidden = protect("phone: +91 98765 43210")
    print("found key:", find_key(hidden, "phone: "))
    raw = bytearray(b64decode(hidden))
    raw[-1] ^= ord("0") ^ ord("9")  # change the last digit without the key
    print("changed without a key:", reveal(b64encode(raw).decode()))
    now = 1_790_000_000  # the clock when Asha asked for a code
    print(
        "one of",
        len(guess_code(now + 20)),
        "codes:",
        make_code(now) in guess_code(now + 20),
    )
