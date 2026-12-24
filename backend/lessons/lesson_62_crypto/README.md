# Lesson 62: A04 Cryptographic Failures

After this lesson you can hide data that you must read again, without inventing your own secret writing.

> The attack in this lesson is only against our own small cipher.

## 1. The problem

When a book is very late, a librarian calls. So the library must keep telephone numbers. A hash does not help, because nobody can call a hash.

A backup of the database is lost in a train. All numbers are readable.

"I will hide them", says a colleague, and writes a clever cipher of ten lines.

## 2. First principles

First ask: **do we need this at all?** What you do not have cannot be stolen. If you do need it, choose the tool by its job:

| Job | Tool | Can we read it again? |
|---|---|---|
| Recognize a password | A slow hash (lesson 53) | No |
| Notice a change | A signature (lesson 54, and lesson 66) | It was never hidden |
| Hide something, and read it again | **Encryption** | Yes, with the key |
| Protect data on its way | HTTPS | Yes, at the other end |

**Encryption** mixes a text with a **key**, a long random number. Without the key, the result looks like noise.

The most important rule is old: assume that the attacker knows your **method**. Only the key is secret. A method that must be secret itself is a bad one. And good methods are public: experts all over the world have tried to break them, for many years.

**In the library:** the safe in the office is a well-known model. Everybody can read in the catalogue how it is built. That is no problem. Only the key must not lie around.

**Where this picture stops being accurate:** a real safe is empty after a theft, so you notice it. Data is copied. It is still there, and you notice nothing.

## 3. Make it work

The colleague's cipher, in [step1_works.py](step1_works.py), changes each letter with one letter of the key `tiger`. When the key is at its end, it begins again.

```python
def mix(data: bytes, key: bytes) -> bytes:
    """Change each letter with one letter of the key. Doing it twice undoes it."""
    return bytes(
        letter ^ other for letter, other in zip(data, cycle(key), strict=False)
    )
```

`^` is a calculation with two numbers (called XOR). One thing is important: if you do it twice with the same number, you get the first number back. `cycle` repeats the key for ever.

```bash
uv run python -m lessons.lesson_62_crypto.step1_works
```

```text
BAEICxdOSUxcQ1RQX1JEQUlTVkBFWQ==
phone: +91 98765 43210
```

It looks very secret.

## 4. Make it break

The attacker has the hidden text, and guesses one thing: each one begins with `phone: `.

```bash
uv run python -m lessons.lesson_62_crypto.step2_breaks
```

```text
found key: b'tigerti'
changed without a key: phone: +91 98765 43219
one of 60 codes: True
```

1. **The key is calculated.** Hidden text `^` known text = key. One line of Python. You see `tiger`, and the beginning of the next `tiger`.
2. **The text is changed without the key.** The last digit was 0, and now it is 9. Nobody notices.
3. **The code is guessed.** Our colleague also makes codes for a new password, with `random` and the clock. But `random` *calculates* its values. Whoever knows the beginning, knows all of them. The attacker tries the last 60 seconds, and the code is among them.

```bash
TRY=step2_breaks uv run pytest lessons/lesson_62_crypto
```

```text
4 failed, 4 passed
```

(The other tests prove that the attacks work, and check the version from step 3.)

## 5. Make it right

Do not invent. Take a recipe that experts have put together. [step3_better.py](step3_better.py) uses **Fernet**, from the package `cryptography`:

```python
box = MultiFernet([Fernet(NEW_KEY), Fernet(OLD_KEY)])


def protect(text: str) -> str:
    return box.encrypt(text.encode()).decode()


def reveal(hidden: str) -> str:
    return box.decrypt(hidden).decode()


def make_code() -> str:
    return f"{secrets.randbelow(10**6):06}"
```

```bash
uv run python -m lessons.lesson_62_crypto.step3_better
```

```text
gAAAAABrLPp7llAn6ch_BOtfjG5I21yiJPlshxRa ...
the same number twice looks the same: False
+91 98765 43210
changed without a key: refused
after the change of keys: +91 11111 22222
```

(The first line is another one each time.)

- **Hidden:** Fernet uses AES, a method that the whole world has tested.
- **Never equal:** each text gets its own random beginning, like the salt in lesson 53. So nobody sees that two members have the same number.
- **Sealed:** if the content was changed, `decrypt` raises `InvalidToken`. It never returns something half right. (The very last letter before `==` has some unused bits. Another letter there can mean the same content.)
- **Two keys:** `MultiFernet` locks with the first key, and opens with all. So you can change the key without closing the library. `rotate` opens an old text, and locks it with the newest key.
- **`secrets`** instead of `random` for everything that nobody may guess.

What is **not** hidden: how long the text is, and when it was locked. The time stands readable in front.

### Where is the key?

This is now the most important question. If the key is in the same database, the thief has both.

- The key comes from the environment (lesson 12), or from a special service for keys. It is never in Git, and never in the database.
- **Backups of the database and of the key are kept in two different places.**
- If the key is lost, the data is lost. Nobody can help you.

### Data on its way

Between the browser and us, HTTPS does this work. It hides the text, seals it, and proves that the server is really ours. We set it up in lesson 79. The connection from the app to PostgreSQL needs encryption too, if it leaves the computer. For that, the address of the database gets `?sslmode=verify-full`, the server needs a certificate, and the app needs the certificate of the authority that signed it (`sslrootcert`).

## 6. Make it fast

```bash
uv run python -m lessons.lesson_62_crypto.measure
```

| Text | Hide | Read again |
|---|---|---|
| A telephone number | 12 µs | 6 µs |
| 1 MB | 23 ms | 24 ms |

(6 cores, Python 3.14.4. A µs is a millionth of a second.) For small fields, you never notice it. Compare it with Argon2: that one is slow **on purpose**, and Fernet is not, because its key cannot be guessed.

There are two real costs:

- **Space:** 15 letters became 100. 1,000,000 became 1,333,432.
- **Search:** the database cannot search in hidden columns, sort them, or make useful indexes. `WHERE phone = '...'` finds nothing, because the same number looks different each time.

So hide the few columns that need it, and not everything.

## 7. Trade-offs

| What is hidden | Protects against | Does not protect against |
|---|---|---|
| The whole disk (a setting of the computer) | A stolen disk | Somebody who is inside the running server |
| Single columns, by the app | A stolen backup, a curious administrator of the database | Somebody who takes over the app: it has the key |
| Nothing kept | Everything | (nothing to protect) |

## What changed in the Smart Library

Nothing new is hidden, because we **keep little**: a name, an email address, and loans. We checked the list:

- Passwords: Argon2 (lesson 53). Sessions: 256 random bits from `secrets`, kept only as a hash (lesson 54).
- The login cookie travels only over HTTPS. With `production`, HSTS is on (lesson 60).
- The email address stays readable. We must search for it at each login. Encryption of the whole disk is the better tool here.

## Checklist

- [ ] For each piece of personal data: do we need it, and for how long?
- [ ] No cipher of our own. No MD5 or SHA-1 for security. No simple SHA-256 for passwords.
- [ ] `secrets` for all tokens and codes, never `random`.
- [ ] Keys are neither in Git nor in the database, and there is a plan to change them.
- [ ] HTTPS everywhere, also to the database if it is on another computer.

## Remember

- What you do not keep cannot be stolen.
- Hash: never read again. Encryption: read again with the key.
- Never invent a cipher. "It looks secret" proves nothing.
- Encryption makes a big secret into a small one: the key. Look after it.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [OWASP Top 10:2025, A04 Cryptographic Failures](https://owasp.org/Top10/2025/A04_2025-Cryptographic_Failures/)
- [cryptography: Fernet](https://cryptography.io/en/latest/fernet/)
- [Python: secrets](https://docs.python.org/3/library/secrets.html)
- [PostgreSQL: SSL support](https://www.postgresql.org/docs/16/libpq-ssl.html)
- [test_lesson.py](test_lesson.py) checks the claims.
