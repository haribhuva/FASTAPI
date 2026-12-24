# Lesson 53: Identity, permission and password hashing

After this lesson you can keep passwords so that even a thief with the whole database cannot simply read them.

## 1. The problem

Until now, everybody may do everything in our library. Whoever knows the address can delete books. We need a login, so we must keep passwords.

But databases are stolen again and again: a forgotten copy, a mistake in the code, a laptop on a train. Many people use the same password everywhere. So a stolen password from our small library opens Asha's mail, too.

## 2. First principles

First, keep two questions apart:

| Question | Name | Example | If it fails |
|---|---|---|---|
| Who are you? | **Identity** (authentication) | "I am Asha, and here is my password" | 401 |
| May you do this? | **Permission** (authorization) | "Asha is no librarian" | 403 |

Now to the password. To check it, we need not **know** it. We must only **recognize** it. So we keep a fingerprint, a **hash**. That is a calculation which turns any text into a value of fixed length. The same text always gives the same value, and one changed letter gives a completely different one. From a hash, nobody can calculate back.

But an attacker does not calculate back. They **guess**: hash `dragon123`, and look whether the same value is in the table. A computer guesses very quickly. So a password hash needs two things:

1. **Salt:** some random letters for each member, which are hashed together with the password. So two equal passwords have different hashes, and the attacker must begin again for each member.
2. **Slowness:** each guess should cost a lot of time and memory. For one honest login, that does not matter. For a billion guesses, it does.

**Why not encrypt?** What is encrypted can be decrypted by whoever has the key. A thief who has the database often has the key too. A hash has no key at all.

**In the library:** we do not keep a copy of your key. We keep a wax print of it. We can see whether your key fits.

**Where this picture stops being accurate:** from a wax print, one can make a key. From a good hash, one cannot.

## 3. Make it work

[step1_works.py](step1_works.py) asks both questions, with plain passwords:

```bash
uv run python -m lessons.lesson_53_passwords.step1_works
```

```text
wrong password: None
right password: asha@example.com - may delete books: False
```

It works. And it is a disaster that has not happened yet.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) uses SHA-256, a famous hash. Then it plays the thief. (All people and passwords here are invented.)

```bash
uv run python -m lessons.lesson_53_passwords.step2_breaks
```

```text
plain: Summer2026!
asha@example.com   a5c95e887dbf1c0a49fd...
ben@example.com    c20cf9879666a76500bb...
chitra@example.com c20cf9879666a76500bb...
dev@example.com    e57940587900621044e4...
after 2.3 ms and 480 guesses: {'asha@example.com': 'Summer2026!', 'ben@example.com': 'dragon123', 'chitra@example.com': 'dragon123'}
```

- Ben and Chitra have the same hash. So everybody sees that they have the same password.
- Three of four passwords were found with 480 guesses, in 2.3 milliseconds. `Summer2026!` looks difficult, and has a capital letter, digits and a sign. But people always do it in the same way.
- Dev's password survived. It is **long**: "seven quiet otters read novels".

## 5. Make it right

[step3_better.py](step3_better.py) uses **Argon2**, a hash that was made for passwords. The package is `pwdlib`, which the FastAPI documentation recommends too.

```python
hasher = PasswordHash.recommended()
NOBODY = hasher.hash("there is no such member")


def log_in(stored, email, password):
    known = stored.get(email)
    try:
        right, new_hash = hasher.verify_and_update(password, known or NOBODY)
    except UnknownHashError:
        return None
    if known is None or not right:
        return None
    if new_hash is not None:
        stored[email] = new_hash
    return email
```

- **Unknown members cost the same time.** Without `NOBODY`, the answer for an unknown address would come at once, and for a known one later. With a stopwatch, an attacker could find out who is a member.
- **One answer for everything.** Never say "this email address is unknown".
- **`verify_and_update`** also says whether the hash was made with older, weaker settings. Then we save a new one. The login is the only moment when we know the password.

```bash
uv run python -m lessons.lesson_53_passwords.step3_better
```

```text
$argon2id$v=19$m=65536,t=3,p=4$PhuK0CiFPaKGOTz7CmfCEQ$gUWr0W/Ma/+LlR2/TLgbAMMvTnnLEkBZVsOKd9rgLIc
$argon2id$v=19$m=65536,t=3,p=4$rssPyhhr4Vl+PZC6PF5j2w$1HTRKWjFNsLhsykoQuupUgHqEdY3V68eqy0Sgf4ovFI
wrong:   None
right:   ben@example.com
unknown: None
```

Ben and Chitra have the same password, and different hashes. Read one of them: `m=65536` is the memory in KB (64 MB), `t=3` the number of rounds, and `p=4` the number of threads. Then come the salt and the hash. The salt is not secret. It must only be different.

## 6. Make it fast

This time, "fast" is the enemy. We ask: is it slow enough, and can our server still bear it?

```bash
uv run python -m lessons.lesson_53_passwords.measure
```

Our computer: 6 cores, 14 GB of memory, Python 3.14.4. Another program was running at the same time, so your numbers may be better.

| Hash | Time for one | Guesses each second |
|---|---|---|
| SHA-256 | 0.0034 ms | 292,275 |
| Argon2 | 253 ms | **4** |

Special hardware guesses SHA-256 billions of times faster than our Python program. Argon2 needs a lot of memory for each guess, and that makes such hardware expensive.

But look at our own server, when many people log in at once:

| Logins at the same moment | Each second | Memory |
|---|---|---|
| 1 | 4 | 85 MB |
| 4 | 6 | 277 MB |
| 8 | 7 | 533 MB |
| 40 | 7 | **2,584 MB** |

FastAPI runs up to 40 `def` functions at the same time (lesson 20). So 40 people, or one attacker, can take 2.5 GB of memory with logins, and it is not even faster. So we allow only a few at once:

```python
HashingSeat = Annotated[
    None, Depends(hashing_seat, scope="function", max_concurrency=CHECKS_AT_ONCE)
]
```

`max_concurrency` lets only so many requests into this dependency at once. The others wait, and they do not occupy a thread while waiting. (With two server processes, each has its own limit.) `scope="function"` gives the seat back as soon as the route has finished.

## 7. Trade-offs

| Choice | What it costs | Remark |
|---|---|---|
| Argon2 | Time and memory for each login | OWASP recommends at least 19 MB and 2 rounds. `pwdlib` takes more |
| bcrypt | Only the first 72 bytes of a password count | For old systems |
| SHA-256 | Your members' passwords | Never for passwords. It is fine for long random tokens (lesson 54) |
| Let others do the login ("log in with ...") | You depend on them | Then you keep no passwords at all |

**Rules for a password:** long is better than complicated. OWASP says: at least 15 characters if there is no second step, and at least 64 must be possible. Do not force people to change it every few months.

## What changed in the Smart Library

- `POST /members` wants a `password` with 15 to 128 characters. Only the hash is saved.
- [app/passwords.py](../../app/passwords.py) hashes and checks, four at a time.
- Migration 0004 adds the column `password_hash`. It may be empty: members from the time before have no password yet, and cannot log in.

After you pull this version, run `uv sync` and `uv run alembic upgrade head`.

## Remember

- "Who are you?" is not "may you do this?". 401 is not 403.
- A password hash needs salt, and must be slow.
- The same answer and the same time for "unknown" and "wrong".
- Limit how many run at once, because slow hashes can block **you**.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [OWASP: Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)
- [OWASP: Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html), about length and equal answers
- `reference/fastapi/docs/en/docs/tutorial/security/oauth2-jwt.md`, about `pwdlib`
- `reference/fastapi/docs/en/docs/advanced/advanced-dependencies.md`, about `max_concurrency`
- [test_lesson.py](test_lesson.py) checks the claims. The numbers come from real runs of [measure.py](measure.py).
