# Lesson 53: Solutions

## Easy

1. 401. We do not know who they are.
2. 403. We know her, and she may not.
3. 401.

Because then an attacker can try many addresses, and learn who is a member.

## Medium

`my_rules.py`:

```python
COMMON = {"passwordpassword", "123456789012345", "qwertyuiopasdfgh"}


def problem_with(password: str, email: str) -> str | None:
    small = password.lower()
    name = email.split("@")[0].lower()
    if not 15 <= len(password) <= 128:
        return "Use 15 to 128 characters"
    if small in COMMON:
        return "Too many people use this password"
    if len(name) >= 4 and name in small:
        return "Do not use your name"
    if len(set(small)) == 1:
        return "Use more than one letter"
    return None
```

`test_my_rules.py`:

```python
import pytest

from lessons.lesson_53_passwords.my_rules import problem_with


@pytest.mark.parametrize(
    ("password", "good"),
    [
        ("seven quiet otters", True),
        ("x7!Kp", False),
        ("a b" * 50, False),
        ("PasswordPassword", False),
        ("asha loves long books", False),
        ("zzzzzzzzzzzzzzzzzzzz", False),
    ],
)
def test_the_rules(password: str, good: bool) -> None:
    assert (problem_with(password, "asha@example.com") is None) is good


def test_a_short_name_is_no_problem() -> None:
    assert problem_with("the bold journey home", "jo@example.com") is None
```

## Hard

`my_rescue.py`:

```python
import hashlib

from pwdlib import PasswordHash

hasher = PasswordHash.recommended()
MARK = "sha256+"
NOBODY = hasher.hash("there is no such member")


def old_hash(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def wrap(old: str) -> str:
    return MARK + hasher.hash(old)


def log_in(stored: dict[str, str], email: str, password: str) -> bool:
    value = stored.get(email)
    if value is None:
        hasher.verify(password, NOBODY)
        return False
    if value.startswith(MARK):
        right = hasher.verify(old_hash(password), value.removeprefix(MARK))
        if right:
            stored[email] = hasher.hash(password)
        return right
    return hasher.verify(password, value)
```

`test_my_rescue.py`:

```python
from lessons.lesson_53_passwords.my_rescue import log_in, old_hash, wrap


def test_an_old_hash_is_protected_without_the_password() -> None:
    old = old_hash("dragon123")
    stored = {"asha@example.com": wrap(old)}
    assert old not in stored["asha@example.com"]
    assert not log_in(stored, "asha@example.com", "wrong")
    assert not log_in(stored, "asha@example.com", old)
    assert log_in(stored, "asha@example.com", "dragon123")
    assert stored["asha@example.com"].startswith("$argon2id$")
    assert log_in(stored, "asha@example.com", "dragon123")
```

Run `wrap` over the whole table tonight, and delete all copies of the old hashes. If the old hashes were stolen earlier, only new passwords help.

## Quiz

1. Identity: who are you? Permission: what may you do?
2. Equal passwords get different hashes. So an attacker must guess for each member separately.
3. So that billions of guesses become too expensive.
4. An encrypted password can be read by whoever has the key. A hash can be read by nobody.
5. So that the answer takes equally long, and nobody learns who is a member.
