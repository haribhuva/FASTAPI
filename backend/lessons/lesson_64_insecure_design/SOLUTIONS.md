# Lesson 64: Solutions

## Easy

1. The plan. Nobody thought about joining twice.
2. The code.
3. The plan. (It can be a decision, too. Then write it down.)
4. The code. The plan was good.

## Medium

| What can go wrong? | What do we do? | Test |
|---|---|---|
| Somebody extends for ever | At most two times | Three tries, the third is refused |

`my_extend.py`:

```python
from datetime import date, timedelta

from sqlalchemy import update
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from lessons.lesson_64_insecure_design.library import RefusedError


class Base(DeclarativeBase):
    pass


class MyLoan(Base):
    __tablename__ = "my_loans"

    id: Mapped[int] = mapped_column(primary_key=True)
    due_on: Mapped[date]
    extensions: Mapped[int] = mapped_column(default=0)


def extend(session: Session, loan_id: int) -> None:
    loan = session.get_one(MyLoan, loan_id)
    one_more = (
        update(MyLoan)
        .where(MyLoan.id == loan_id)
        # Only if nobody else was quicker since we have looked.
        .where(MyLoan.extensions == loan.extensions, MyLoan.extensions < 2)
        .values(due_on=loan.due_on + timedelta(days=28), extensions=loan.extensions + 1)
    )
    if session.execute(one_more).rowcount == 0:
        raise RefusedError("this loan cannot be extended")
    session.commit()
```

`test_my_extend.py`:

```python
from datetime import date

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from lessons.lesson_64_insecure_design.library import RefusedError
from lessons.lesson_64_insecure_design.my_extend import Base, MyLoan, extend


def test_a_loan_is_extended_at_most_twice() -> None:
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(MyLoan(due_on=date(2026, 3, 1)))
        session.commit()
        extend(session, 1)
        extend(session, 1)
        with pytest.raises(RefusedError):
            extend(session, 1)
        assert session.get_one(MyLoan, 1).due_on == date(2026, 4, 26)
```

And there is a second question for the plan: should somebody be able to extend while others are waiting for the book?

## Hard

| What can go wrong? | What do we do? |
|---|---|
| Somebody tries all 1,000,000 codes | 5 tries for each code |
| An old SMS is found later | A code ends after 10 minutes |
| A code is seen by somebody else after its use | It works once |
| Somebody lets us send 10,000 SMS, and we pay | 3 codes in an hour for each member. And a limit for all together |
| Somebody asks for three codes in Asha's name, so she gets none herself | Not solved here. A limit for each address helps (lesson 65) |
| The answer betrays who is a member | "If this number is known, a code is on its way" |

`my_code.py`:

```python
import hmac
import secrets
from dataclasses import dataclass

from lessons.lesson_64_insecure_design.library import RefusedError


@dataclass
class Sent:
    code: str
    at: float
    tries: int = 0


class Codes:
    def __init__(self) -> None:
        self.current: dict[int, Sent] = {}
        self.sent_at: dict[int, list[float]] = {}

    def send(self, member_id: int, now: float) -> str:
        times = [at for at in self.sent_at.get(member_id, []) if at > now - 3600]
        if len(times) >= 3:
            raise RefusedError("too many codes")
        self.sent_at[member_id] = [*times, now]
        code = f"{secrets.randbelow(10**6):06}"
        self.current[member_id] = Sent(code, now)
        return code

    def check(self, member_id: int, code: str, now: float) -> bool:
        sent = self.current.get(member_id)
        if sent is None or sent.tries >= 5 or now > sent.at + 600:
            return False
        sent.tries += 1
        if not hmac.compare_digest(sent.code.encode(), code.encode()):
            return False
        del self.current[member_id]
        return True
```

`test_my_code.py`:

```python
import pytest

from lessons.lesson_64_insecure_design.library import RefusedError
from lessons.lesson_64_insecure_design.my_code import Codes


def test_a_code_works_once_and_not_for_long() -> None:
    codes = Codes()
    code = codes.send(1, now=0)
    assert not codes.check(2, code, now=1)
    assert codes.check(1, code, now=1)
    assert not codes.check(1, code, now=2)
    late = codes.send(1, now=10)
    assert not codes.check(1, late, now=611)


def test_after_five_wrong_tries_the_right_code_is_useless() -> None:
    codes = Codes()
    code = codes.send(1, now=0)
    for _ in range(5):
        assert not codes.check(1, "wrong", now=1)
    assert not codes.check(1, code, now=1)


def test_only_three_codes_in_an_hour() -> None:
    codes = Codes()
    for now in (0, 1, 2):
        codes.send(1, now)
    with pytest.raises(RefusedError):
        codes.send(1, now=3)
    assert codes.send(1, now=3601)
```

3. 3 codes with 5 tries each are 15 tries for 1,000,000 possibilities: 0.0015 % in an hour. In a whole year, without a break, it is about 12 %. So let somebody look when it happens again and again (lesson 67).

## Quiz

1. They check the plan that you had. If the plan forgets something, the test forgets it too.
2. What are we building? What can go wrong? What do we do about it? Did we do a good job?
3. Eve needs only 40 requests. That looks like a normal visitor.
4. The loans that we want to prevent do not exist yet. The row of the member exists always.
5. So that somebody decides it knowingly, and nobody believes that it is solved.
