"""Step 1: the partner library sends us a parcel with new books."""

import hashlib
import pickle

from lessons.lesson_66_integrity.library import BOOKS


def pack(books: list) -> tuple[bytes, str]:
    """Return the parcel, and its hash as a control number."""
    parcel = pickle.dumps(books)
    return parcel, hashlib.sha256(parcel).hexdigest()


def unpack(parcel: bytes, control: str) -> list:
    if hashlib.sha256(parcel).hexdigest() != control:
        raise ValueError("The parcel was damaged on its way")
    return pickle.loads(parcel)


if __name__ == "__main__":
    parcel, control = pack(BOOKS)
    print(len(parcel), "bytes, control number", control[:12], "...")
    print(unpack(parcel, control))
