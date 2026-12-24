# Lesson 59: Solutions

## Easy

1. Allowed.
2. Refused. It is not HTTPS, so anybody on the way could change the picture.
3. Refused. The host is `covers.example.evil.example`, which belongs to `evil.example`.
4. Refused. The host is `evil.example`. The part before `@` is a user name.
5. Refused. This number belongs to an inner network.

## Medium

`my_redirect.py`:

```python
from urllib.parse import urlsplit

import httpx2

from lessons.lesson_59_access_ssrf.step3_better import ForbiddenAddressError


def check(address: str, hosts: set[str]) -> None:
    try:
        parts = urlsplit(address)
    except ValueError as error:
        raise ForbiddenAddressError(address) from error
    if parts.scheme != "https" or parts.netloc not in hosts:
        raise ForbiddenAddressError(address)


def fetch_with_one_hop(
    address: str, hosts: set[str], transport: httpx2.BaseTransport | None = None
) -> bytes:
    with httpx2.Client(transport=transport, timeout=5) as client:
        for _ in range(2):
            check(address, hosts)
            response = client.get(address, follow_redirects=False)
            if response.status_code == 200:
                return response.content
            if "Location" not in response.headers:
                break
            address = response.headers["Location"]
    raise ForbiddenAddressError(address)
```

`netloc` is the whole part between `//` and `/`. So a user name or a port is refused too, because then it is not equal to a name in `hosts`. A short `Location` such as `/new.png` is refused as well. That is strict, but safe.

`test_my_redirect.py`:

```python
import httpx2
import pytest

from lessons.lesson_59_access_ssrf.my_redirect import fetch_with_one_hop
from lessons.lesson_59_access_ssrf.step3_better import ForbiddenAddressError

HOSTS = {"covers.example", "images.example"}
START = "https://covers.example/emma.png"


def shop(goal: str) -> httpx2.MockTransport:
    def answer(request: httpx2.Request) -> httpx2.Response:
        if request.url.host == "images.example":
            return httpx2.Response(200, content=b"(a picture)")
        return httpx2.Response(302, headers={"Location": goal})

    return httpx2.MockTransport(answer)


def test_one_good_hop() -> None:
    transport = shop("https://images.example/emma.png")
    assert fetch_with_one_hop(START, HOSTS, transport) == b"(a picture)"


@pytest.mark.parametrize("goal", ["http://127.0.0.1/", "https://[broken", START])
def test_a_bad_hop_or_too_many(goal: str) -> None:
    with pytest.raises(ForbiddenAddressError):
        fetch_with_one_hop(START, HOSTS, shop(goal))
```

This version reads the whole answer at once. In a real app, keep the limit for the size from step 3.

## Hard

`my_doors.py`:

```python
from fastapi import FastAPI
from fastapi.testclient import TestClient


def open_doors(app: FastAPI, allowed: set[str]) -> list[str]:
    client = TestClient(app)
    return [
        path
        for path, methods in app.openapi()["paths"].items()
        if "get" in methods and path not in allowed
        if client.get(path).status_code != 401
    ]
```

`test_my_doors.py`:

```python
from lessons.lesson_59_access_ssrf import step2_breaks, step3_better
from lessons.lesson_59_access_ssrf.my_doors import open_doors


def test_the_forgotten_door_is_found() -> None:
    assert open_doors(step2_breaks.app, set()) == ["/members/export"]
    assert open_doors(step2_breaks.app, {"/members/export"}) == []


def test_the_better_app_is_closed() -> None:
    assert open_doors(step3_better.app, set()) == []
```

It tries what an attacker tries. The word `Depends` says only that there is *some* dependency. It may be the wrong one. And a lock on the router stands in another place.

## Quiz

1. If somebody forgets a rule, nobody gets in.
2. The request comes from our own server, and that one is allowed to go there.
3. There are too many ways to write a forbidden address, and you will miss one.
4. An allowed website could send it to a forbidden place.
5. Otherwise you do not know whether the test can find the mistake at all.
