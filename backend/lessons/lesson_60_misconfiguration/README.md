# Lesson 60: A02 Security Misconfiguration

After this lesson your app refuses to start on the internet with dangerous settings.

> Demonstrate this only against your own local app.

## 1. The problem

On your computer, everything is comfortable: errors show many details, the password of the office is `admin`, and every host is welcome.

On Friday evening, the app goes on the internet, with the **same** settings. It works at once, so nobody looks again.

## 2. First principles

The code is right. The **settings** are wrong. This is number 2 of the OWASP list.

Comfortable and safe are often opposites:

| Setting | On your computer | On the internet |
|---|---|---|
| Error pages with code | A great help | A map for the attacker |
| A known password | Quick | The first thing that everybody tries |
| `/docs` | Useful | A list of all doors |

So the app must know **where** it is. And somebody must compare. People forget such checks on Friday evening. A program does not.

**In the library:** during the building works, all doors stand open and the key hangs on a nail. That is practical. Before the opening day, somebody goes round with a list. Only when every line has a tick, the front door opens.

**Where this picture stops being accurate:** the opening day comes once. An app goes online again with **each** new version. So the check must run at each start.

## 3. Make it work

[step1_works.py](step1_works.py) has a small app with comfortable settings. The settings come from the environment (lesson 12), and `debug=True` gives long error pages.

```bash
uv run python -m lessons.lesson_60_misconfiguration.step1_works
```

```text
Dune
a page with all routes: 200
```

## 4. Make it break

[step2_breaks.py](step2_breaks.py) says `environment="production"`, but nobody looks at the rest. A visitor asks for book 99, which does not exist:

```bash
uv run python -m lessons.lesson_60_misconfiguration.step2_breaks
```

```text
an error page with 4806 letters
  shows 'IndexError': True
  shows 'step1_works.py': True
  shows 'titles[number]': True
list of all routes: 200
password 'admin': welcome
```

The number of letters may differ on your computer, because the page contains the paths of **your** files. With this page, a visitor reads our code.

```bash
TRY=step2_breaks uv run pytest lessons/lesson_60_misconfiguration
```

```text
2 failed, 7 passed
```

## 5. Make it right

[step3_better.py](step3_better.py) goes round with the list:

```python
rules = {
    "debug must be off": not settings.debug,
    "admin_password is well known": password not in KNOWN_PASSWORDS,
    "admin_password needs 15 letters": len(password) >= 15,
    "allowed_hosts must not contain *": "*" not in settings.allowed_hosts,
    "secure_cookies must be on": settings.secure_cookies,
}
return [problem for problem, good in rules.items() if not good]
```

If the list is not empty, the app does not start.

- **All problems at once**, and not only the first one. So you repair them in one go.
- **The name of the setting, never its value.** This text will stand in a log.
- **Do not start** at all. A warning would be read by nobody.

```bash
uv run python -m lessons.lesson_60_misconfiguration.step3_better
```

```text
the app does not start: debug must be off; admin_password is well known; admin_password needs 15 letters; allowed_hosts must not contain *; secure_cookies must be on
an error page: Internal Server Error
list of all routes: 404
```

`FastAPI(openapi_url=None)` takes away the list of all routes, and with it `/docs`. That is no strong protection. An attacker can guess `/members`. The real locks are the rules from lessons 57 to 59. But we need not hand out a map.

**The other direction is important too:** use the same settings on a test server as on the internet. Otherwise you test another app than the one you publish. Only the passwords must be different.

## 6. Make it fast

The check runs once, when the app starts. No request becomes slower. There is nothing to measure.

But it saves time for people: the error comes in the first second, and not after the attack.

## 7. Trade-offs

- **Refuse to start**: safe, but one wrong setting stops the whole library. So check the settings **before** you replace the old version.
- **Warn only**: the library stays open, and the hole too.
- **Safe values from the beginning**, and comfort only where you ask for it: the best way. Whoever forgets everything gets the safe version. In our real app, `secure_cookies` is `True` unless you say otherwise.

**One gap is left:** `environment` itself is `local` if nobody sets it, because that is easier for learning. If you forget `LIBRARY_ENVIRONMENT=production` on the server, or misspell its **name**, nothing is checked. So the app writes its environment into the log when it starts. And after each release, look from the outside: `/docs` must answer 404.

The list also finds only the worst mistakes. A password such as `library-library` is long, and still bad.

## What changed in the Smart Library

- `LIBRARY_ENVIRONMENT` is `local` or `production`. See [.env.example](../../.env.example).
- With `production`, [app/settings.py](../../app/settings.py) refuses to start with: the example password or a short one, cookies without `secure`, `*` or nothing in `allowed_hosts`, and origins without `https://`.
- With `production`, there is no `/docs`.
- And each answer carries one more header: `Strict-Transport-Security: max-age=31536000`. It tells the browser: "for one year, use only HTTPS with us." This is called **HSTS**. Turn it on only when HTTPS works, because the browser will not go back.

Try it (nothing is changed on your computer):

```bash
LIBRARY_ENVIRONMENT=production LIBRARY_SECURE_COOKIES=false uv run python -c "import app.main"
```

At the end of a long text, you see which settings are refused.

## Checklist

- [ ] The app knows whether it is on the internet.
- [ ] Dangerous settings stop it at the start. The text names no secret.
- [ ] No known or example password. No unused accounts, routes and packages.
- [ ] Error pages show a number, and no code.
- [ ] Safe headers are on every answer (lesson 51).
- [ ] Test server and real server have the same settings, but different passwords.

## Remember

- Right code with wrong settings is still open.
- Let a program check the list, at each start.
- Better no app than an open one.
- The safe value should be the one you get when you do nothing.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [OWASP Top 10:2025, A02 Security Misconfiguration](https://owasp.org/Top10/2025/A02_2025-Security_Misconfiguration/)
- `reference/fastapi/docs/en/docs/how-to/conditional-openapi.md`
- [MDN: Strict-Transport-Security](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Strict-Transport-Security)
- [test_lesson.py](test_lesson.py) checks the claims.
