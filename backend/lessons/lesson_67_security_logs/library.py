"""A small login, and an attack that takes ten minutes."""

import logging
import sys
from collections.abc import Iterator

SECRET = "a quiet reading room"
MEMBERS = {"asha@example.com": 1, "ben@example.com": 2}

# (second, email, password)
Attempt = tuple[float, str, str]


def visits() -> Iterator[Attempt]:
    """Two honest people, and somebody who tries 40 passwords."""
    # Asha was in a hurry. She typed her password into the field for the email.
    yield 0, SECRET, ""
    yield 5, "asha@example.com", SECRET
    for n in range(40):
        yield 60 + n * 15, "ben@example.com", f"guess number {n}"


def show_logs(*names: str) -> None:
    """Print log lines without a time, so that the output is always the same."""
    logging.basicConfig(
        stream=sys.stdout, level=logging.INFO, format="%(levelname)s %(message)s"
    )
