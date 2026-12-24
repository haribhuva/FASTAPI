# Lesson 54: Sessions and JWT

After this lesson you can choose how your app remembers who is logged in, and say why.

> The database number in section 6 comes from a real run with PostgreSQL 16.16, installed directly on a computer, without Docker.

## 1. The problem

Asha has logged in. A second later, her browser asks for `/loans`. HTTP forgets everything after each request (lesson 6). So who is asking now? She cannot send her password with every click.

## 2. First principles

After the login, we give the visitor a **token**: a text that stands for "this is Asha". There are two kinds:

| | **Session** | **JWT** (JSON Web Token) |
|---|---|---|
| The token is | a long random number | a small text with facts, and a **signature** |
| Where are the facts? | In **our** list | In the token itself |
| To check it | Look into the list | Calculate the signature |
| To end it | Delete the line | Not possible, until it runs out |

A **signature** is a value that can only be calculated with a secret key. If somebody changes one letter of the text, the signature does not fit any more.

**In the library:** a session is a cloakroom number. The number means nothing by itself. Our list knows whose coat it is. A JWT is a letter with our stamp: "The bearer is Asha, valid until 4 o'clock." Every desk can check the stamp without asking anybody. But we cannot call the letter back.

**Where this picture stops being accurate:** a letter exists once. A token is only text. Whoever copies it has it completely.

## 3. Make it work

[step1_works.py](step1_works.py) does both:

```python
token = secrets.token_urlsafe(32)  # 32 random bytes, for a session
jwt.encode(claims, key, algorithm="HS256")  # a JWT
```

The module `secrets` gives random values that nobody can predict. Never use `random` for tokens.

```bash
uv run python -m lessons.lesson_54_sessions_jwt.step1_works
```

```text
session token: V38SYJV8i3A_-0_mUS332rvtKl5tu9uKsHmOX930S6w
  the list says: Asha
JWT: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiaXNzIjoic21hcnQtbGlicmFyeSIsImlhdCI6MTc5ODEwOTIyMSwiZXhwIjoxNzk4MTEwMTIxfQ.bkLLyNazweXTSt7fHHNbKVETg4DHtptmHEPIs8lfW8I
  the paper says: Asha
```

A JWT has three parts, with dots between them: a header, the facts (they are called **claims**), and the signature. The usual claims have short names: `sub` (about whom), `iss` (who made it), `iat` (when), `exp` (until when).

## 4. Make it break

```bash
uv run python -m lessons.lesson_54_sessions_jwt.step2_breaks
```

```text
home-made paper: eyJtZW1iZXIiOiAiMSJ9
  changed by Asha, the app now sees: Ben
a JWT is not secret: 1
  guessed key: changeme
  Asha signs a new paper. The app sees: Ben
after logout, the session belongs to: None
after logout, the JWT still says: 1
```

1. **No signature.** The strange letters are only base64 (lesson 44). Asha unpacks the text, changes a number, and is Ben.
2. **It is not secret.** Everybody can read a JWT without a key. It is signed, and not encrypted. Never write a secret into it.
3. **A weak key.** Asha has a real token. So she can try keys on her own computer, for as long as she wants. With `changeme`, she makes tokens for everybody.
4. **Logout does nothing.** The JWT is still valid. A stolen one is, too.

## 5. Make it right

From [step3_better.py](step3_better.py). If you use a JWT, check **everything**:

```python
claims = jwt.decode(
    token,
    key,
    algorithms=["HS256"],  # we choose, and not the paper
    issuer="smart-library",
    options={"require": ["exp", "iss", "sub"]},
)
```

- `algorithms`: the header of the token names its method. An attacker could write "none" there. So **we** say which one we accept.
- `require`: without it, a token that has no `exp` would be valid for ever.
- The key has 32 random bytes. It belongs into the settings, and never into Git.

For our browser visitors, a session is simpler. The token travels in a **cookie**:

```python
response.set_cookie(
    "library_session",
    token,
    httponly=True,
    secure=True,
    samesite="lax",
    max_age=12 * 60 * 60,
)
```

| Rule | What it prevents |
|---|---|
| `httponly` | A script in the page cannot read the token |
| `secure` | It never travels without encryption (your own computer is allowed) |
| `samesite="lax"` | Other websites cannot send it along with a form (lesson 56) |
| `max_age` | It ends by itself |

```bash
uv run python -m lessons.lesson_54_sessions_jwt.step3_better
```

```text
good:    1
expired: None
forged:  None
before the login: 401
library_session=YbcnKPOITotbKeeFU2eudO2peiueVWY-4suIRqVK3I8; HttpOnly; Max-Age=43200; Path=/; SameSite=lax; Secure
after the login:  Asha
after the logout: 401
```

## 6. Make it fast

People say: "JWT is faster, because it needs no database." Is that true?

```bash
uv run python -m lessons.lesson_54_sessions_jwt.measure
```

Our computer: 6 cores, 14 GB of memory, Python 3.14.4.

| To find out who asks | Time | Size of the token |
|---|---|---|
| Check a JWT | 231 µs | 171 letters |
| Find one of 100,000 sessions in the database | 2,098 µs | 43 letters |

(A second run: 227 and 2,075 µs.) The JWT is about nine times faster. But 2 milliseconds are nothing for a page that asks the database anyway. It matters if many services must check the token, and none of them has the list.

## 7. Trade-offs

| | Session | JWT |
|---|---|---|
| Logout works at once | **yes** | no |
| A stolen token can be stopped | **yes** | only when it runs out |
| A changed role counts at once | **yes** | no, if the role is in the token |
| Several services without a common database | difficult | **good** |
| What you must protect | the table | the key. Whoever has it is everybody |

**For one app with one database: sessions.** Take a JWT if there is a reason, and keep it short-lived. The next lesson shows how.

Do not keep tokens in the `localStorage` of a browser. Every script in the page can read them there.

## What changed in the Smart Library

- [app/login.py](../../app/login.py) has `POST /login`, `POST /logout` and `GET /me`. The session is in a cookie for 12 hours.
- The table `login_sessions` (migration 0004) does **not** keep the token, but only its SHA-256 fingerprint. So whoever steals the table cannot log in with it. A quick hash is right here: nobody can guess 32 random bytes.
- In `/docs`, first run `POST /login`. Your browser keeps the cookie, and all other requests on this page are logged in.

## Remember

- A session is a number, and we have the list. A JWT is a signed text, and there is no list.
- Signed does not mean secret.
- `algorithms=[...]`, `exp`, a long random key. Always.
- A cookie: `HttpOnly`, `Secure`, `SameSite`.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [OWASP: Session Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)
- [PyJWT: Usage](https://pyjwt.readthedocs.io/en/stable/usage.html), about `algorithms`, `require` and the length of keys
- `reference/fastapi/docs/en/docs/advanced/response-cookies.md`
- [test_lesson.py](test_lesson.py) checks the claims.
