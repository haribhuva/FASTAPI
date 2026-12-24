# Lesson 62: Solutions

## Easy

1. A slow hash. Nobody needs to read a password again.
2. Encryption. Somebody must read it again.
3. Do not keep it. What you do not have cannot be stolen.
4. HTTPS.

## Medium

`my_owner.py`:

```python
import json

from lessons.lesson_62_crypto.step3_better import protect, reveal


class WrongOwnerError(Exception):
    pass


def protect_for(member_id: int, text: str) -> str:
    return protect(json.dumps({"owner": member_id, "text": text}))


def reveal_for(member_id: int, hidden: str) -> str:
    content = json.loads(reveal(hidden))
    if content["owner"] != member_id:
        raise WrongOwnerError
    return content["text"]
```

`test_my_owner.py`:

```python
import pytest

from lessons.lesson_62_crypto.my_owner import (
    WrongOwnerError,
    protect_for,
    reveal_for,
)


def test_a_secret_belongs_to_one_member() -> None:
    bens = protect_for(2, "+91 98765 43210")
    assert reveal_for(2, bens) == "+91 98765 43210"
    with pytest.raises(WrongOwnerError):
        reveal_for(1, bens)
```

The attacker cannot change the owner inside, because then Fernet refuses the whole text.

## Hard

`my_rotation.py`:

```python
from sqlalchemy import select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from lessons.lesson_62_crypto.step3_better import change_key


class Base(DeclarativeBase):
    pass


class Phone(Base):
    __tablename__ = "phones"

    id: Mapped[int] = mapped_column(primary_key=True)
    hidden: Mapped[str]


def change_all_keys(session: Session, batch: int = 100) -> int:
    last, count = 0, 0
    while True:
        question = select(Phone).where(Phone.id > last).order_by(Phone.id).limit(batch)
        rows = session.scalars(question).all()
        if not rows:
            return count
        last = rows[-1].id
        for row in rows:
            row.hidden = change_key(row.hidden)
        session.commit()
        count += len(rows)
```

`test_my_rotation.py`:

```python
from cryptography.fernet import Fernet
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from lessons.lesson_62_crypto.my_rotation import Base, Phone, change_all_keys
from lessons.lesson_62_crypto.step3_better import NEW_KEY, OLD_KEY


def test_after_the_change_the_new_key_is_enough() -> None:
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    old, new = Fernet(OLD_KEY), Fernet(NEW_KEY)
    with Session(engine) as session:
        texts = [f"+91 {number}" for number in range(250)]
        session.add_all(Phone(hidden=old.encrypt(t.encode()).decode()) for t in texts)
        session.commit()
        assert change_all_keys(session) == 250
        found = session.scalars(select(Phone.hidden).order_by(Phone.id)).all()
        assert [new.decrypt(hidden).decode() for hidden in found] == texts
```

We walk through the table with the last number, as in lesson 44. Until every row is changed, some still need the old key. If the program stops in the middle, nothing is broken: the box knows both keys. Simply start it again. In a real app, members change their numbers meanwhile, so lock each batch with `with_for_update()` (lesson 39).

Old **backups** need the old key too. Keep it in a safe place as long as you keep them.

## Quiz

1. From a hash, nobody comes back. Encrypted text can be opened again with the key.
2. It is only another way of writing. There is no key.
3. It refuses the whole text with `InvalidToken`.
4. Its values can be calculated. It was made for games and statistics.
5. No. The thief opens everything. Keep the key in another place.
