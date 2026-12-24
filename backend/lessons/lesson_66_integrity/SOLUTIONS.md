# Lesson 66: Solutions

## Easy

1. A hash is enough. It is about accidents, and not about an attacker.
2. A signature, or better: do not read the price back at all. Look it up in the database.
3. A signature.
4. A hash is enough, **if** the website is the right one. The hash came by another way than the file.

## Medium

`my_replay.py`:

```python
import hmac

from pydantic import BaseModel

from lessons.lesson_66_integrity.step3_better import BadParcelError, Book, make_seal


class Parcel(BaseModel):
    number: int
    books: list[Book]


def pack(number: int, books: list[dict]) -> tuple[bytes, str]:
    parcel = Parcel(number=number, books=books).model_dump_json().encode()
    return parcel, make_seal(parcel)


class Office:
    def __init__(self) -> None:
        self.last = 0

    def unpack(self, parcel: bytes, seal: str) -> list[dict]:
        if not hmac.compare_digest(make_seal(parcel).encode(), seal.encode()):
            raise BadParcelError("The seal is wrong")
        content = Parcel.model_validate_json(parcel)
        if content.number <= self.last:
            raise BadParcelError("This parcel is old")
        self.last = content.number
        return [book.model_dump() for book in content.books]
```

`test_my_replay.py`:

```python
import pytest

from lessons.lesson_66_integrity.library import BOOKS
from lessons.lesson_66_integrity.my_replay import Office, pack
from lessons.lesson_66_integrity.step3_better import BadParcelError


def test_each_parcel_counts_once() -> None:
    office = Office()
    first, second = pack(1, BOOKS), pack(2, BOOKS)
    assert office.unpack(*first) == BOOKS
    assert office.unpack(*second) == BOOKS
    for old in (second, first):
        with pytest.raises(BadParcelError):
            office.unpack(*old)


def test_the_number_cannot_be_changed() -> None:
    parcel, seal = pack(1, BOOKS)
    with pytest.raises(BadParcelError):
        Office().unpack(parcel.replace(b'"number":1', b'"number":2'), seal)
```

A number **next to** the parcel is not sealed. The attacker writes a larger one.

In a real app, `last` is in the database, and is changed in the **same transaction** as the shelves (lesson 40). Otherwise a crash in the middle loses a parcel, or counts it twice.

## Hard

`my_two_keys.py`:

```python
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from lessons.lesson_66_integrity.step3_better import (
    MOST_BYTES,
    BadParcelError,
    Books,
)


def unpack(parcel: bytes, signature: bytes, public: Ed25519PublicKey) -> list[dict]:
    if len(parcel) > MOST_BYTES:
        raise BadParcelError("The parcel is too large")
    try:
        public.verify(signature, parcel)
    except InvalidSignature as error:
        raise BadParcelError("The signature is wrong") from error
    return [book.model_dump() for book in Books.validate_json(parcel)]
```

`test_my_two_keys.py`:

```python
import json

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from lessons.lesson_66_integrity.library import BOOKS
from lessons.lesson_66_integrity.my_two_keys import unpack
from lessons.lesson_66_integrity.step3_better import BadParcelError


def test_only_the_partner_can_sign() -> None:
    partner, stranger = Ed25519PrivateKey.generate(), Ed25519PrivateKey.generate()
    public = partner.public_key()
    parcel = json.dumps(BOOKS).encode()
    assert unpack(parcel, partner.sign(parcel), public) == BOOKS
    for content, signature in (
        (parcel.replace(b"Dune", b"Emma"), partner.sign(parcel)),
        (parcel, stranger.sign(parcel)),
        (parcel, b"nothing"),
    ):
        with pytest.raises(BadParcelError):
            unpack(content, signature, public)
```

The public key may be known to everybody. But we must get it from the partner in a safe way, for example in person. Otherwise a stranger gives us **their** public key.

## Quiz

1. They change the data, and calculate a new hash. Nobody needs a key for that.
2. Its code runs while it is opened.
3. A forged parcel should cost us as little as possible, and its content should not even reach our reader.
4. The seal says who sent it. The sender can make mistakes, or can be attacked too.
5. An old, real message is sent again.
