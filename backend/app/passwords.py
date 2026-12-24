"""Keep passwords as slow hashes with salt (lesson 53)."""

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends
from pwdlib import PasswordHash

hasher = PasswordHash.recommended()

# Checked when nobody has this email address, so that both cases take equally long.
NOBODY = hasher.hash("there is no such member")

# Each check needs about 64 MB of memory, so only a few may run at the same time.
CHECKS_AT_ONCE = 4


def hashing_seat() -> Iterator[None]:
    """A seat for one request that works with a password. The others wait."""
    yield


HashingSeat = Annotated[
    None, Depends(hashing_seat, scope="function", max_concurrency=CHECKS_AT_ONCE)
]


def hash_password(password: str) -> str:
    return hasher.hash(password)


def check_password(password: str, stored: str | None) -> tuple[bool, str | None]:
    """Is the password right? The second value is a better hash, if one is needed."""
    right, new_hash = hasher.verify_and_update(password, stored or NOBODY)
    return right and stored is not None, new_hash
