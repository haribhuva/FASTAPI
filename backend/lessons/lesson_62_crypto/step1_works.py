"""Step 1: hide a telephone number, with a home-made cipher."""

from base64 import b64decode, b64encode
from itertools import cycle


def mix(data: bytes, key: bytes) -> bytes:
    """Change each letter with one letter of the key. Doing it twice undoes it."""
    return bytes(
        letter ^ other for letter, other in zip(data, cycle(key), strict=False)
    )


def hide(text: str, key: bytes) -> str:
    return b64encode(mix(text.encode(), key)).decode()


def show(hidden: str, key: bytes) -> str:
    return mix(b64decode(hidden), key).decode()


if __name__ == "__main__":
    hidden = hide("phone: +91 98765 43210", b"tiger")
    print(hidden)
    print(show(hidden, b"tiger"))
