# Lesson 79: Exercises

## Easy: who believes whom?

What does the app think: who is the visitor?

1. `--no-proxy-headers`. The proxy asks, and writes `X-Forwarded-For: 203.0.113.7`.
2. `--forwarded-allow-ips=172.30.0.10`. The proxy at `172.30.0.10` asks, with the same header.
3. `--forwarded-allow-ips=172.30.0.10`. Somebody at `192.0.2.66` asks the app directly, with the same header.
4. `--forwarded-allow-ips=*`. Somebody at `192.0.2.66` asks the app directly, with the same header.

## Medium: when does the certificate end?

An expired certificate closes your library. In `my_certificate.py`, write a function `days_left(ends: str, now: datetime) -> int`. `ends` looks as Python gives it to you: `"Mar 25 12:00:00 2027 GMT"`.

Hint: `ssl.cert_time_to_seconds` reads this text, and gives seconds. `now.timestamp()` gives seconds too.

Test it with a certificate that ends in 10 days, and with one that ended yesterday. When should a bell ring?

## Hard: a very small proxy

In `my_proxy.py`, write a FastAPI app that hands on `GET` requests to one of two other apps, in turn.

- `make_proxy(apps: list[FastAPI]) -> FastAPI`. Use a `TestClient` for each app inside, so you need no network.
- The status and the body come back unchanged, also for an address with a query, such as `/search?word=dune`. (`request.query_params` has it.)
- Whatever the visitor writes into `X-Forwarded-For` is thrown away. The proxy writes the real address (`request.client.host`).

Test: four requests are shared fairly, and a forged header does not arrive.

## Quiz

1. Why does the app not see the address of the visitor behind a proxy?
2. Why is it dangerous to believe `X-Forwarded-For` from everybody?
3. What does a certificate prove?
4. Why does the app have no published door any more?
5. Why is the first visit with HTTPS slower than the second one?
