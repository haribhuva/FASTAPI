# Lesson 51: Solutions

## Easy

1. The same origin. The path does not count.
2. Different: the scheme.
3. Different: the host.
4. Different: the port.

To the friend: "CORS only stops scripts in browsers from **reading**. Try `curl`. You need a login."

## Medium

`test_my_preflight.py`:

```python
import pytest
from fastapi.testclient import TestClient

from lessons.lesson_51_browser_rules.library import FRONTEND, STRANGER
from lessons.lesson_51_browser_rules.step3_better import safe_app


@pytest.mark.parametrize(
    ("origin", "method", "header", "status"),
    [
        (FRONTEND, "DELETE", "Content-Type", 200),
        (STRANGER, "DELETE", "Content-Type", 400),
        (FRONTEND, "PATCH", "Content-Type", 400),
        (FRONTEND, "DELETE", "X-Library-Card", 400),
    ],
)
def test_the_preflight(origin: str, method: str, header: str, status: int) -> None:
    client = TestClient(safe_app(), base_url="http://localhost")
    answer = client.options(
        "/books",
        headers={
            "Origin": origin,
            "Access-Control-Request-Method": method,
            "Access-Control-Request-Headers": header,
        },
    )
    assert answer.status_code == status
```

## Hard

`my_packing.py`:

```python
import gzip
import json
import secrets
import time

BYTES_EACH_SECOND = 1_000_000


def report(name: str, titles: list[str]) -> None:
    body = json.dumps([{"title": title} for title in titles]).encode()
    start = time.perf_counter()
    packed = gzip.compress(body, compresslevel=5)
    packing = time.perf_counter() - start
    before = len(body) / BYTES_EACH_SECOND * 1000
    after = (len(packed) / BYTES_EACH_SECOND + packing) * 1000
    print(f"{name}: {len(body)} -> {len(packed)} bytes, {before:.1f} -> {after:.1f} ms")


if __name__ == "__main__":
    report("similar", [f"The long story of book {n}" for n in range(100)])
    report("random ", [secrets.token_hex(20) for _ in range(100)])
```

Similar texts shrink to a small part. Random ones shrink much less. (They still shrink, because hexadecimal text uses only 16 different characters.)

It is not worth it for short answers, for data that is packed already, and between two computers with a very quick line.

## Quiz

1. The scheme, the host and the port.
2. The browser. The server only writes down what is allowed.
3. The middleware repeats the origin of whoever asks. So every website is allowed.
4. If the app builds links from it, they lead to the attacker.
5. They become larger, and the work is wasted.
