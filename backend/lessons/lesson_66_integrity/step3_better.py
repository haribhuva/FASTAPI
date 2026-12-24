"""Step 3: first the seal, then the content, and only as data."""

import hmac
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, TypeAdapter

from lessons.lesson_66_integrity.library import BOOKS, KEY
from lessons.lesson_66_integrity.step1_works import pack as pack_simply

MOST_BYTES = 1_000_000


class BadParcelError(Exception):
    pass


class Book(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: Annotated[str, Field(min_length=1, max_length=200)]
    copies: Annotated[int, Field(ge=1, le=1_000)]


Books = TypeAdapter(list[Book])


def make_seal(parcel: bytes) -> str:
    """Nobody can calculate this without the key."""
    return hmac.new(KEY, parcel, "sha256").hexdigest()


def pack(books: list) -> tuple[bytes, str]:
    parcel = Books.dump_json(Books.validate_python(books))
    return parcel, make_seal(parcel)


def unpack(parcel: bytes, seal: str) -> list[dict]:
    if len(parcel) > MOST_BYTES:
        raise BadParcelError("The parcel is too large")
    if not hmac.compare_digest(make_seal(parcel).encode(), seal.encode()):
        raise BadParcelError("The seal is wrong")
    # Only now we look inside. JSON holds texts and numbers, and never code.
    return [book.model_dump() for book in Books.validate_json(parcel)]


if __name__ == "__main__":
    parcel, seal = pack(BOOKS)
    print(unpack(parcel, seal))
    changed = parcel.replace(b'"copies":2', b'"copies":9')
    for name, attempt in (
        ("changed content", (changed, seal)),
        ("a new control number", pack_simply(BOOKS)),
    ):
        try:
            unpack(*attempt)
        except BadParcelError as error:
            print(f"{name}: {error}")
