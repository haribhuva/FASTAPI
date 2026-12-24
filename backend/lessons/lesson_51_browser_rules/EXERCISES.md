# Lesson 51: Exercises

## Easy: the same origin?

Compare each address with `https://library.example`:

1. `https://library.example/books`
2. `http://library.example`
3. `https://api.library.example`
4. `https://library.example:8443`

And: a friend says "nobody else can use my API, because CORS forbids it". What do you answer?

## Medium: play the browser

A browser sends a preflight before a `DELETE`. In `test_my_preflight.py` in this folder, use `safe_app()` from `step3_better.py`, and `TestClient(..., base_url="http://localhost")`. Send `OPTIONS /books` with the headers `Origin`, `Access-Control-Request-Method` and `Access-Control-Request-Headers`. Check:

1. `DELETE` from our frontend is allowed.
2. `DELETE` from a stranger is refused.
3. `PATCH` from our frontend is refused.
4. The header `X-Library-Card` is refused.

```bash
uv run pytest lessons/lesson_51_browser_rules/test_my_preflight.py
```

## Hard: when compression is worth it

In `my_packing.py`, make two lists with 100 books each. One has very similar titles, and the other one has random titles (`secrets.token_hex(20)`). Measure for both: the size before, the size after packing with level 5, and the time.

Then calculate: a visitor's line carries 1 MB in each second. How long does each version take, with the packing? When is packing **not** worth it?

## Quiz

1. What are the three parts of an origin?
2. Who checks the CORS rule: the server, or the browser?
3. Why is `*` with cookies so dangerous here?
4. What can an attacker do with a forged `Host` header?
5. Why do we not pack very small answers?
