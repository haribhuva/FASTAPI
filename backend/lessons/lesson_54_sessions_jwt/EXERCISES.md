# Lesson 54: Exercises

## Easy: session or JWT?

1. One app with one database, used in a browser.
2. Twenty small services of different teams. Each must know who is asking.
3. A bank, where a stolen telephone must be locked out within a second.
4. A link in an email that is valid for 30 minutes: "download your report".

## Medium: a link that runs out

In `my_link.py` in this folder, write:

- `make_link(report_id: int, minutes: float) -> str`: a JWT with the claims `sub` (the report), `exp`, and `aud` with the value `"download"`. (`aud` means audience: what this token is for.)
- `open_link(token: str) -> int | None`

A login token from `make_jwt` must **not** open a report, and a download link must not be a login. Test both. In `jwt.decode`, use `audience="download"`.

```bash
uv run pytest lessons/lesson_54_sessions_jwt/test_my_link.py
```

## Hard: a session that ends when nobody is there

In `my_sessions.py`, write a class `CarefulSessions`. A session ends:

1. after 30 minutes without a request
2. after 12 hours in any case, even if somebody is busy all the time

Give the clock in from outside, as in lesson 52. Test: a visitor comes every 20 minutes. At which time are they logged out?

What would it cost if the sessions were in the database, and each request wrote the time? How could you write less often?

## Quiz

1. Why must the visitor send something with every request?
2. Can Asha read the claims in her JWT? Can she change them?
3. Why do we pass `algorithms=["HS256"]`?
4. Why does logout not work with a simple JWT?
5. Why do we save only a fingerprint of the session token?
