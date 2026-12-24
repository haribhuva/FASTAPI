# Lesson 59: Exercises

## Easy: may our messenger go there?

`PICTURE_HOSTS` is `{"covers.example"}`. Allowed or refused, and why?

1. `https://covers.example/emma.png`
2. `http://covers.example/emma.png`
3. `https://covers.example.evil.example/emma.png`
4. `https://covers.example@evil.example/emma.png`
5. `https://covers.example/emma.png`, but the DNS says that this host has the number `10.0.0.5`.

## Medium: a safe redirect

Our app never follows a redirect. A new picture shop always answers with one redirect, from `covers.example` to `images.example`.

In `my_redirect.py`, write `fetch_with_one_hop(address, hosts, transport) -> bytes`. It follows **at most one** redirect, and checks the new address with the same strict rule: HTTPS, and a host in `hosts`. Everything else raises `ForbiddenAddressError`. (Leave out the DNS question here.)

Hint: the new address is in `response.headers["Location"]`. In `test_my_redirect.py`, use `httpx2.MockTransport` for a good shop, for a shop that sends you to `http://127.0.0.1/`, and for one that redirects for ever.

```bash
uv run pytest lessons/lesson_59_access_ssrf/test_my_redirect.py
```

## Hard: find the forgotten door

In `my_doors.py`, write `open_doors(app, allowed: set[str]) -> list[str]`. It calls every GET route in `app.openapi()["paths"]` without a login. It returns those that do not answer 401 and are not in `allowed`.

Test: `step2_breaks.app` has one open door, and `step3_better.app` has none. Then answer: why is this test better than one that looks for the word `Depends` in the code?

## Quiz

1. What does "closed by default" mean?
2. Why can an attacker reach an inner server with SSRF?
3. Why is a list of allowed hosts better than a list of forbidden ones?
4. Why does our messenger not follow redirects?
5. Why should you see a security test fail first?
