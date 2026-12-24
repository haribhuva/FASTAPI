# Lesson 55: Solutions

## Easy

1. One: this one.
2. All. Afterwards, this device gets a new one.
3. None.
4. One: the family of this ticket.

## Medium

`my_devices.py`:

```python
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from lessons.lesson_55_refresh.library import RefreshToken, now


def devices(session: Session, member_id: int) -> int:
    question = (
        select(func.count(RefreshToken.family.distinct()))
        .where(RefreshToken.member_id == member_id)
        .where(RefreshToken.used.is_(False), RefreshToken.ends_at > now())
    )
    return session.scalar(question)


def log_out_everywhere(session: Session, member_id: int) -> None:
    session.execute(delete(RefreshToken).where(RefreshToken.member_id == member_id))
    session.commit()
```

`test_my_devices.py`:

```python
from sqlalchemy.orm import Session

from lessons.lesson_55_refresh.library import in_memory
from lessons.lesson_55_refresh.my_devices import devices, log_out_everywhere
from lessons.lesson_55_refresh.step1_works import log_in
from lessons.lesson_55_refresh.step3_better import refresh


def test_devices() -> None:
    with Session(in_memory()) as session:
        _, laptop = log_in(session, 1)
        log_in(session, 1)
        _, bens = log_in(session, 2)
        refresh(session, laptop)
        assert devices(session, 1) == 2
        log_out_everywhere(session, 1)
        assert (devices(session, 1), devices(session, 2)) == (0, 1)
        assert refresh(session, bens)
```

## Hard

`test_my_race.py`:

```python
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from lessons.lesson_55_refresh.library import Base
from lessons.lesson_55_refresh.step1_works import log_in
from lessons.lesson_55_refresh.step3_better import PleaseLogInError, refresh


def test_one_ticket_gives_one_new_ticket(postgres: Engine) -> None:
    Base.metadata.create_all(postgres)
    with Session(postgres) as session:
        _, ticket = log_in(session, 1)
    start = Barrier(8)

    def use(_: int) -> str | None:
        with Session(postgres) as session:
            session.connection()
            start.wait()
            try:
                return refresh(session, ticket)[1]
            except PleaseLogInError:
                return None

    with ThreadPoolExecutor(8) as pool:
        new = [found for found in pool.map(use, range(8)) if found]
    assert len(new) == 1
    with Session(postgres) as session, pytest.raises(PleaseLogInError):
        refresh(session, new[0])
```

1. Exactly one. The others wait for the lock of the row, and then they see `used`.
2. No. The seven others showed a used ticket, so the family ended.

For a theft, that is right. For an honest app that sends the same request twice by accident, it is annoying. So a good app sends only one refresh at a time.

## Quiz

1. It cannot be taken back. So a stolen one should be worthless soon.
2. The refresh token must be ended, and we must notice a second use. The access token should need no look into a list.
3. Each ticket works once, and is exchanged for a new one.
4. We cannot see which of the two is honest.
5. All old logins must end.
