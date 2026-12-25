# Lesson 79: Solutions

## Easy

1. The proxy, `172.30.0.10`. The header is ignored.
2. `203.0.113.7`. This is right.
3. `192.0.2.66`. The header is ignored, because it does not come from the proxy.
4. `203.0.113.7`. This is wrong. The visitor has forged it.

## Medium

`my_certificate.py`:

```python
import ssl
from datetime import datetime


def days_left(ends: str, now: datetime) -> int:
    seconds = ssl.cert_time_to_seconds(ends) - now.timestamp()
    return int(seconds // 86_400)
```

`test_my_certificate.py`:

```python
from datetime import UTC, datetime

from lessons.lesson_79_proxy.my_certificate import days_left

ENDS = "Mar 25 12:00:00 2027 GMT"


def test_ten_days() -> None:
    assert days_left(ENDS, datetime(2027, 3, 15, 12, tzinfo=UTC)) == 10


def test_it_ended_yesterday() -> None:
    assert days_left(ENDS, datetime(2027, 3, 26, 12, tzinfo=UTC)) == -1
```

Caddy renews a certificate long before its end. So if only a few days are left, the renewal has failed several times already. Ring the bell then, for example at 10 days, and not on the last day.

## Hard

`my_proxy.py`:

```python
from itertools import cycle

from fastapi import FastAPI, Request, Response
from fastapi.testclient import TestClient


def make_proxy(apps: list[FastAPI]) -> FastAPI:
    proxy = FastAPI()
    copies = cycle([TestClient(app) for app in apps])

    @proxy.get("/{path:path}")
    def hand_on(path: str, request: Request) -> Response:
        # Only our own header goes on. So nothing forged can arrive.
        headers = {"X-Forwarded-For": request.client.host}
        answer = next(copies).get(
            f"/{path}",
            params=request.query_params,
            headers=headers,
            follow_redirects=False,
        )
        kind = answer.headers["content-type"]
        return Response(answer.content, answer.status_code, media_type=kind)

    return proxy
```

`test_my_proxy.py`:

```python
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

from lessons.lesson_79_proxy.my_proxy import make_proxy


def make_copy(name: str) -> FastAPI:
    app = FastAPI()

    @app.get("/")
    def answer(request: Request) -> list[str]:
        return [name, request.headers["x-forwarded-for"]]

    @app.get("/search")
    def search(word: str) -> str:
        return word

    return app


def test_fair_and_honest() -> None:
    proxy = make_proxy([make_copy("one"), make_copy("two")])
    visitor = TestClient(proxy, client=("192.0.2.66", 50_000))
    forged = {"X-Forwarded-For": "203.0.113.7"}
    answers = [visitor.get("/", headers=forged).json() for _ in range(4)]
    assert [name for name, _ in answers] == ["one", "two", "one", "two"]
    assert {address for _, address in answers} == {"192.0.2.66"}
    assert visitor.get("/nothing").status_code == 404
    assert visitor.get("/search?word=dune").json() == "dune"
```

`{path:path}` takes the whole rest of the address, also with slashes. A real proxy hands on much more: other methods, headers, cookies, large bodies. That is why we use a finished one.

## Quiz

1. The connection to the app comes from the proxy, and not from the visitor.
2. Everybody could write any address. Limits and alarms would be useless.
3. That this server really belongs to the name in the address line. It does not prove that the people behind it are honest.
4. Otherwise somebody could go around the proxy: without encryption, and with forged headers.
5. The browser and the server must first agree on a key.
