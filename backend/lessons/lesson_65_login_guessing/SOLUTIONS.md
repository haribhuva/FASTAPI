# Lesson 65: Solutions

## Easy

1. Spraying.
2. Probably an honest person.
3. Guessing.
4. Stuffing. The pairs come from another website.

## Medium

`my_house.py`:

```python
import ipaddress


def house(address: str) -> str:
    try:
        number = ipaddress.ip_address(address)
    except ValueError:
        return address
    if number.version == 4:
        return address
    return str(ipaddress.ip_network((address, 64), strict=False))
```

`test_my_house.py`:

```python
import pytest

from lessons.lesson_65_login_guessing.my_house import house
from lessons.lesson_65_login_guessing.step3_better import Guard


@pytest.mark.parametrize(
    ("address", "expected"),
    [
        ("10.0.0.1", "10.0.0.1"),
        ("2001:db8:1:2:aaaa::1", "2001:db8:1:2::/64"),
        ("testclient", "testclient"),
    ],
)
def test_the_name_of_a_house(address: str, expected: str) -> None:
    assert house(address) == expected


def test_a_house_has_one_bucket() -> None:
    guard = Guard()
    answers = [
        guard.log_in("asha@example.com", "wrong", house(f"2001:db8::{n:x}"), 0)
        for n in range(100)
    ]
    assert answers.count("wrong") == 5
```

## Hard

`my_stamp.py`:

```python
import hmac
import secrets

from app.limits import Buckets
from lessons.lesson_65_login_guessing.library import is_right
from lessons.lesson_65_login_guessing.step3_better import Guard

KEY = secrets.token_bytes(32)


def make_stamp(email: str) -> str:
    return hmac.new(KEY, email.encode(), "sha256").hexdigest()


def is_known(email: str, stamp: str) -> bool:
    return hmac.compare_digest(make_stamp(email).encode(), stamp.encode())


class StampGuard(Guard):
    def __init__(self) -> None:
        super().__init__()
        self.strangers = Buckets(50, 1 / 10, clock=lambda: self.now)

    def log_in(
        self, email: str, password: str, address: str, now: float, stamp: str = ""
    ) -> str:
        self.now = now
        pair = f"{address} {email}"
        # The strangers come last. Else, one single address could use up all their tries.
        if (
            self.pairs.wait_for(pair) > 0
            or self.addresses.wait_for(address) > 0
            or (not is_known(email, stamp) and self.strangers.wait_for(email) > 0)
        ):
            return "please wait"
        if not is_right(email, password):
            return "wrong"
        self.pairs.refill(pair)
        self.addresses.give_back(address)
        return "welcome"
```

`test_my_stamp.py`:

```python
from lessons.lesson_65_login_guessing.my_stamp import StampGuard, is_known, make_stamp

BEN = "ben@example.com"


def test_only_the_owner_with_a_stamp_gets_in_during_an_attack() -> None:
    guard = StampGuard()
    answers = [guard.log_in(BEN, "wrong", f"house {n}", 0) for n in range(1_000)]
    assert answers.count("wrong") == 50
    right = (BEN, "a quiet reading room", "10.0.0.1", 0)
    assert guard.log_in(*right) == "please wait"
    assert guard.log_in(*right, stamp=make_stamp(BEN)) == "welcome"


def test_one_address_alone_does_not_use_up_the_tries_of_all_strangers() -> None:
    guard = StampGuard()
    for _ in range(600):
        guard.log_in(BEN, "wrong", "6.6.6.6", 0)
    answer = guard.log_in(BEN, "a quiet reading room", "10.0.0.1", 0)
    assert answer == "welcome"


def test_a_stamp_is_for_one_account() -> None:
    assert is_known(BEN, make_stamp(BEN))
    assert not is_known(BEN, make_stamp("asha@example.com"))
    assert not is_known(BEN, "ä")
```

A thief with a stamp is only treated as "known". They still need the password, and the other two limits still count. In a real app, the stamp travels in a cookie with `httponly` and `secure`. OWASP describes this idea as *device cookies*.

## Quiz

1. An attacker can trigger it on purpose, and lock out the owner.
2. The check is slow. Many requests at the same moment would all pass before the first mistake is counted.
3. An attacker could log in to an account of their own after every few guesses.
4. People do the same simple things to follow it, and attackers know that.
5. A second proof, such as a passkey. And a different password for each website.
