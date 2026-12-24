# Lesson 56: Solutions

## Easy

1. No. The browser does not add this header by itself.
2. Yes. With `lax`, a foreign link is enough to log people out. With `none`, even a picture whose address is `/logout` does it. It is annoying, though not dangerous.
3. This is not CSRF. The page wants to read, and CORS forbids it.
4. Yes. For the browser, both belong to the same site. Only a look at `Origin` helps.

## Medium

`my_partner.py`:

```python
from fastapi import FastAPI

from lessons.lesson_56_csrf.library import make_app
from lessons.lesson_56_csrf.step3_better import OnlyOurPages

SCHOOL = "https://school.example"


def partner_app() -> FastAPI:
    app = make_app("none", change_by_link=False)
    app.add_middleware(OnlyOurPages, allowed_origins={SCHOOL})
    return app
```

`test_my_partner.py`:

```python
import pytest

from lessons.lesson_56_csrf.library import EVIL, OURS, Browser
from lessons.lesson_56_csrf.my_partner import SCHOOL, partner_app


@pytest.mark.parametrize(
    ("page", "status"),
    [
        (OURS, 200),
        (SCHOOL, 200),
        (EVIL, 403),
        ("http://school.example", 403),
        ("https://school.example.evil.example", 403),
    ],
)
def test_who_may_send_gifts(page: str, status: int) -> None:
    asha = Browser(partner_app(), "none")
    assert asha.go(page, "POST", "/gifts", {"to": "ben"}) == status
```

The school is another site. So the cookie needs `SameSite=none` here. Then the look at `Origin` is the only protection left.

## Hard

`my_token.py`:

```python
import hmac
import secrets

KEY = secrets.token_bytes(32)


def make_form_token(session: str) -> str:
    return hmac.new(KEY, session.encode(), "sha256").hexdigest()


def is_good(session: str, form_token: str) -> bool:
    # As bytes, because compare_digest refuses texts with letters such as ä.
    return hmac.compare_digest(make_form_token(session).encode(), form_token.encode())
```

`test_my_token.py`:

```python
from lessons.lesson_56_csrf.my_token import is_good, make_form_token


def test_a_form_token_belongs_to_one_session() -> None:
    token = make_form_token("session of asha")
    assert is_good("session of asha", token)
    assert not is_good("session of ben", token)
    assert not is_good("session of asha", "ä")
    assert not is_good("session of asha", "0" * 64)
```

2. Reading our page from a foreign origin is exactly what the browser forbids (lesson 51). The foreign page can send a form, but it cannot look into ours.

## Quiz

1. The browser adds our cookie to every request to our address.
2. CORS only forbids reading the answer. The request itself arrives.
3. A normal link, so a `GET`.
4. The browser.
5. An attacker can own an address that **contains** our name.
