"""Step 2: DO NOT USE IN PRODUCTION. Two bad ways to keep passwords."""

import hashlib
import time

from lessons.lesson_53_passwords.library import PEOPLE, guesses


def quick_hash(password: str) -> str:
    """SHA-256 is an excellent hash, but it is much too quick for passwords."""
    return hashlib.sha256(password.encode()).hexdigest()


def crack(stolen: dict[str, str]) -> dict[str, str]:
    """Hash each guess once, and look which stolen hash is the same."""
    known = {quick_hash(guess): guess for guess in guesses()}
    return {who: known[value] for who, value in stolen.items() if value in known}


if __name__ == "__main__":
    print("plain:", PEOPLE["asha@example.com"])
    stolen = {who: quick_hash(password) for who, password in PEOPLE.items()}
    for who, value in stolen.items():
        print(f"{who:18} {value[:20]}...")
    start = time.perf_counter()
    found = crack(stolen)
    needed = (time.perf_counter() - start) * 1000
    print(f"after {needed:.1f} ms and {len(guesses())} guesses:", found)
