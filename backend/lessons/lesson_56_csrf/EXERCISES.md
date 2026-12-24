# Lesson 56: Exercises

## Easy: is CSRF possible?

1. An app keeps its token in the header `Authorization`. The frontend adds it to each request.
2. `GET /logout` ends the session, which is kept in a cookie.
3. A foreign page reads `GET /my-loans` with a script. CORS does not allow this origin.
4. A cookie with `SameSite=strict`, and the attacker controls `https://old.library.example`.

## Medium: a friendly partner

The website `https://school.example` may send gifts, too. In `my_partner.py` in this folder, write `partner_app()`. It uses `make_app("none", change_by_link=False)` and `OnlyOurPages` with this origin.

Test in `test_my_partner.py`: our page, the school and the evil page. Then test two origins that only **look** like the school: with `http` instead of `https`, and `https://school.example.evil.example`.

```bash
uv run pytest lessons/lesson_56_csrf/test_my_partner.py
```

## Hard: a token in the form

Before `Sec-Fetch-Site` existed, each form had a secret token. In `my_token.py`, write:

- `make_form_token(session: str) -> str`
- `is_good(session: str, form_token: str) -> bool`

There must be no list. Use `hmac.new(KEY, session.encode(), "sha256").hexdigest()`, a signature with a secret key, and compare with `hmac.compare_digest`. This function needs the same time for every wrong value, so nobody can feel their way forward letter by letter.

1. The token of Asha must not work for Ben.
2. Why can the foreign page not simply read the token out of our form?

## Quiz

1. Why is the request of a foreign form "logged in"?
2. Why does CORS not stop it?
3. What does `SameSite=lax` still let through?
4. Who writes the header `Origin`: the script, or the browser?
5. Why must we compare the whole host, and not only look for a part of it?
