"""Step 3: a tested recipe, and a key that can be changed."""

import secrets

from cryptography.fernet import Fernet, InvalidToken, MultiFernet

# New keys for each run. A real app reads them from its settings.
OLD_KEY, NEW_KEY = Fernet.generate_key(), Fernet.generate_key()
# It writes with the first key, and can still read with all of them.
box = MultiFernet([Fernet(NEW_KEY), Fernet(OLD_KEY)])


def protect(text: str) -> str:
    return box.encrypt(text.encode()).decode()


def reveal(hidden: str) -> str:
    return box.decrypt(hidden).decode()


def change_key(hidden: str) -> str:
    """Open with any known key, and lock again with the newest one."""
    return box.rotate(hidden).decode()


def make_code() -> str:
    return f"{secrets.randbelow(10**6):06}"


if __name__ == "__main__":
    first, second = protect("+91 98765 43210"), protect("+91 98765 43210")
    print(first[:40], "...")
    print("the same number twice looks the same:", first == second)
    print(reveal(first))
    changed = first[:-10] + ("A" if first[-10] != "A" else "B") + first[-9:]
    try:
        reveal(changed)
    except InvalidToken:
        print("changed without a key: refused")
    old = Fernet(OLD_KEY).encrypt(b"+91 11111 22222").decode()
    fresh = change_key(old)
    print("after the change of keys:", Fernet(NEW_KEY).decrypt(fresh).decode())
