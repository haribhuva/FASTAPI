# Lesson 67: Solutions

## Easy

1. Yes.
2. No. Everybody who reads it can set a new password.
3. Better not. It tells what somebody is interested in. The path without the question and without the member is enough.
4. Yes, certainly. Changes of rights are the most important events.

## Medium

`my_bells.py`:

```python
from lessons.lesson_67_security_logs.step3_better import Bell


class MemberBells:
    def __init__(self, most_members: int = 1_000) -> None:
        self.most_members = most_members
        self.bells: dict[int, Bell] = {}

    def note(self, member_id: int, now: float) -> bool:
        bell = self.bells.pop(member_id, None) or Bell(count=5, seconds=300)
        # Put it back at the end. So the first one has been quiet for longest.
        self.bells[member_id] = bell
        if len(self.bells) > self.most_members:
            self.bells.pop(next(iter(self.bells)))
        return bell.rings(now)
```

`test_my_bells.py`:

```python
from lessons.lesson_67_security_logs.my_bells import MemberBells


def test_only_the_attacked_member_rings() -> None:
    bells = MemberBells()
    assert not any(bells.note(member, now=0) for member in range(40))
    assert [bells.note(2, now) for now in range(4)] == [False, False, False, True]


def test_the_quietest_member_is_forgotten() -> None:
    bells = MemberBells(most_members=2)
    for member in (1, 2, 1, 3):
        bells.note(member, now=0)
    assert list(bells.bells) == [1, 3]
```

## Hard

`my_net.py`:

```python
import logging
import re

SECRET = re.compile(
    r"""\b(password|token|cookie)=("[^"]*"|'[^']*'|\S+)""", re.IGNORECASE
)
EMAIL = re.compile(r"[\w.+-]+@[\w.-]+")


class HideSecrets(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        text = SECRET.sub(r"\1=(hidden)", record.getMessage())
        record.msg = EMAIL.sub("(hidden)", text)
        record.args = ()
        return True
```

`\1` puts the first group back, which is the word before the `=`.

`test_my_net.py`:

```python
import logging

import pytest

from lessons.lesson_67_security_logs.my_net import HideSecrets


@pytest.mark.parametrize(
    ("line", "expected"),
    [
        ("login password='a quiet room' failed", "login password=(hidden) failed"),
        ("GET /reset?token=8f3a done", "GET /reset?token=(hidden) done"),
        ("mail to asha@example.com", "mail to (hidden)"),
        ("login_failed member=2", "login_failed member=2"),
    ],
)
def test_secrets_are_hidden(line: str, expected: str) -> None:
    record = logging.LogRecord("x", logging.INFO, "", 1, "%s", (line,), None)
    assert HideSecrets().filter(record)
    assert record.getMessage() == expected
```

It does not catch `{"password": "..."}`, `pwd=...`, or a password in the field for the name. The list of possible mistakes has no end.

## Quiz

1. Nobody reads it in time. The attack is found after weeks.
2. People sometimes type their password into this field. And our own number is enough.
3. One call is enough. If it rang for every further try, people would switch it off.
4. An attacker inside the server deletes the lines about themselves.
5. It finds only what you thought of. It is better not to write secrets at all.
