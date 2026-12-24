# Lesson 56: CSRF, requests in somebody else's name

After this lesson you can stop foreign websites from using the login of your visitors.

## 1. The problem

Asha is logged in to the library. She opens another website: "Click here for free prizes!" She clicks. A moment later, one of her books belongs to Eve.

Nobody stole her password, and nobody stole her cookie. How is that possible?

## 2. First principles

A browser adds the cookies of a website to **every** request to this website. It does not matter much **which page** asked for it. That is comfortable: you follow a link to the library, and you are logged in already.

But a foreign page can contain a form that sends to **our** address:

```html
<form action="https://library.example/gifts" method="post">
  <input type="hidden" name="to" value="eve">
  <button>Free prizes!</button>
</form>
```

The browser adds Asha's cookie. For our app, the request looks completely right. This attack is called **CSRF** (cross-site request forgery).

**In the library:** a clerk knows Asha's signature. Somebody puts a form under her hand while she signs a greeting card. The signature is real. The wish is not.

**Where this picture stops being accurate:** Asha does not even see a form. A script on the page can press the button by itself.

**Does CORS not help?** No. CORS stops foreign pages from **reading** the answer (lesson 51). Here, nobody wants to read. The damage is done when the request arrives.

## 3. Make it work

We have no real browser in a test. So [library.py](library.py) has a small `Browser` that follows the same rules for cookies and headers. [step1_works.py](step1_works.py) uses our own page:

```bash
uv run python -m lessons.lesson_56_csrf.step1_works
```

```text
200 ['asha gives a book to ben']
```

## 4. Make it break

Now Asha clicks on the foreign page. (All of this happens only inside our own program.)

```bash
uv run python -m lessons.lesson_56_csrf.step2_breaks
```

```text
SameSite=none
  a form:  200
  a link:  200
  result:  ['asha gives a book to eve', 'asha gives a book to eve']
SameSite=lax
  a form:  401
  a link:  200
  result:  ['asha gives a book to eve']
```

`SameSite` is a rule in the cookie. It tells the browser when to keep the cookie back:

| Value | Foreign form (POST) | Foreign link (GET) |
|---|---|---|
| `none` | the cookie goes along | goes along |
| `lax` | is kept back | goes along |
| `strict` | is kept back | is kept back |

`lax` stopped the form. But the app had an address `GET /gifts/new?to=eve` that **changes** something. A link is enough for that.

## 5. Make it right

Three rules together:

**1. A GET never changes anything.** You know this from lesson 7. Now you see that it is also a question of security.

**2. `SameSite=lax`** (or `strict`) for the login cookie.

**3. Look where a change comes from.** From [step3_better.py](step3_better.py):

```python
def is_ours(self, headers):
    origin = headers.get("origin")
    if origin in self.allowed_origins:
        return True
    site = headers.get("sec-fetch-site")
    if site is not None:
        return site in {"same-origin", "none"}
    return origin is None or urlsplit(origin).netloc == headers.get("host")
```

- **`Origin`** is the page that asked. A script cannot change this header. The browser writes it.
- **`Sec-Fetch-Site`** is the browser's own judgement: `same-origin`, `same-site`, `cross-site`, or `none` (the visitor typed the address). It also notices when `http://` asks `https://`. We believe it first.
- Older browsers send only `Origin`. Then we compare the host and the port, which is `urlsplit(...).netloc`. We compare the **whole** text. A test like `"library.example" in origin` would also accept `https://library.example.evil.example`.
- If both headers are missing, it is no modern browser, but a program such as `curl`. It does not have Asha's cookies.

```bash
uv run python -m lessons.lesson_56_csrf.step3_better
```

```text
our page:     200
foreign form: 403
foreign link: 404
['asha gives a book to ben']
```

**Why not only `SameSite`?** It asks about the *site*, and not about the *origin*. For the browser, `https://evil.library.example` belongs to the same site as `https://library.example`. If somebody takes over a forgotten subdomain, `lax` does not help. OWASP says too: `SameSite` alone is not enough.

FastAPI helps a little as well: it reads JSON only if the request says `Content-Type: application/json`. A foreign **form** cannot send that. And a foreign script with this header needs a preflight, which CORS refuses.

## 6. Make it fast

The check compares two short texts. No list and no database are needed. The older way, a secret token in each form, needs a new value for each visitor, and code in each form.

## 7. Trade-offs

| Way | What it costs | When to use it |
|---|---|---|
| `Origin` and `Sec-Fetch-Site` | Very old browsers send neither | Our way, for APIs with a cookie |
| `SameSite=strict` | Whoever follows a link from a mail seems to be logged out | For banks and offices |
| A secret token in each form (CSRF token) | More code in the app and in the frontend | Pages with classic forms, and old browsers |
| No cookie: a token in the header `Authorization` | The frontend must keep the token somewhere, and scripts can read it | Mobile apps |

If our own script adds the login to each request, there is no CSRF. The danger comes from what the browser adds **by itself**: cookies, and also passwords from its built-in login window (HTTP Basic).

## What changed in the Smart Library

- [app/browser_rules.py](../../app/browser_rules.py) has `OnlyOurPages`. The allowed origins are the same as for CORS.
- No `GET` in our library changes anything. It stays like this.

## Remember

- A browser adds cookies by itself, also if a foreign page asks.
- CORS protects reading. It does not stop a request.
- GET never changes anything.
- `SameSite`, **and** a look at `Origin`.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [OWASP: Cross-Site Request Forgery Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
- [MDN: Sec-Fetch-Site](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Sec-Fetch-Site)
- `reference/fastapi/docs/en/docs/advanced/strict-content-type.md`
- [test_lesson.py](test_lesson.py) checks the claims, with a pretended browser.
