"""Members with their passwords, and the list of an attacker."""

import hashlib
from collections.abc import Callable

# In this lesson, we use a quick hash, so that the attack does not take an hour.
# A real app uses Argon2 (lesson 53).


def quick_hash(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


STORED = {
    "asha@example.com": quick_hash("passwordpassword"),
    "ben@example.com": quick_hash("a quiet reading room"),
}

# Such lists can be found on the internet. Real ones have thousands of lines.
COMMON = [
    "123456789012345",
    "qwertyuiopasdfgh",
    "iloveyouiloveyou",
    "aaaaaaaaaaaaaaaa",
    "libraryadmin2026",
    "letmeinletmeinnow",
    "passwordpassword",
    "monkeymonkeymonkey",
]


def is_right(email: str, password: str) -> bool:
    return STORED.get(email, "") == quick_hash(password)


# An attempt: email, password, address of the computer, and the time in seconds.
LogIn = Callable[[str, str, str, float], str]
