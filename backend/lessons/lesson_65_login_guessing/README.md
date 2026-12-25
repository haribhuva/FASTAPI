# Lesson 65: A07 Authentication Failures

After this lesson nobody can guess passwords for hours at your login, and nobody can lock out the owner.

> Demonstrate this only against your own local app.

## 1. The problem

Asha's password is `passwordpassword`. It has 16 letters, so our rule from lesson 53 accepted it.

On the internet, there are lists with the most common passwords. A program tries them one by one. Our login answers patiently: wrong, wrong, wrong, welcome.

A colleague closes the hole: after five wrong tries, the account is locked. The next morning, **no librarian** can log in. Somebody has typed five wrong passwords for each of them.

## 2. First principles

A login is a question that everybody may ask. So an attacker can ask often. There are three ways:

| Attack | What happens |
|---|---|
| **Guessing** | Many passwords for one account |
| **Spraying** | One common password for many accounts. Each account sees only one wrong try |
| **Stuffing** | Pairs of email and password, stolen from another website. They work wherever people use the same password twice |

Two defences work together:

1. **Bad passwords do not get in.** Then a list does not help.
2. **Trying costs time.** Then a list of 10,000 passwords takes a week, instead of 17 minutes. That buys time. Only a good password really stops it.

And there is a trap. Every punishment for "too many wrong tries" can be **used by the attacker** against the owner. So ask of each rule: whom does it hit, if somebody triggers it on purpose?

**In the library:** at the door, a visitor tries one key after another. A good porter says to **this visitor**: "Please wait a minute." A bad porter bricks up the door. Then the owner of the key cannot get in either.

**Where this picture stops being accurate:** a visitor stands in front of you, and is one person. On the internet, one attacker can use thousands of computers. We come back to that.

## 3. Make it work

[step1_works.py](step1_works.py) has a login that says "welcome" or "wrong".

```bash
uv run python -m lessons.lesson_65_login_guessing.step1_works
```

```text
welcome
wrong
```

(This lesson uses a quick hash, so that the attack does not take an hour. A real app uses Argon2.)

## 4. Make it break

```bash
uv run python -m lessons.lesson_65_login_guessing.step2_breaks
```

```text
Asha's password: passwordpassword
Ben's password:  None
With a lock, Asha's password: None
Ben himself, with the right password: locked
```

- Without a limit, Asha's password falls. Ben's is in no list.
- With the lock from [step2_breaks.py](step2_breaks.py), Asha's password is safe. But Ben is **locked out**, with the right password. The attacker did not need to know anything about him, except his email address.

There are two weak versions, so you can test both:

```bash
TRY=simple uv run pytest lessons/lesson_65_login_guessing
TRY=lock uv run pytest lessons/lesson_65_login_guessing
```

```text
3 failed, 8 passed
4 failed, 7 passed
```

## 5. Make it right

### Slow down the visitor, and not the account

We use the buckets from lesson 52. There are two kinds, from [step3_better.py](step3_better.py):

```python
# One address against one account: 5 tries, and then one each minute.
self.pairs = Buckets(5, 1 / 60, ...)
# One address against all accounts together: 20 tries, then one in 10 seconds.
self.addresses = Buckets(20, 1 / 10, ...)
```

The first one stops guessing. The second one stops spraying. Ben sits at **another** address, so his bucket is full.

Three details decide whether it works:

- **Take the token before the check.** The check with Argon2 takes a quarter of a second. If we counted afterwards, 100 requests at the same moment would all begin with an empty list of mistakes.
- **After a good login**, the bucket for this pair is full again. An honest person may mistype.
- **But the bucket of the address gets back only its one token.** Otherwise Eve logs in to **her own** account after every few guesses, and washes herself clean. There is a test for that.

### Refuse passwords that everybody would try

Rules such as "one capital letter and one digit" do not help much. People write `Password1!`, and attackers know it. OWASP recommends to compare with a list of the most common passwords. Such lists contain mostly short ones, and we ask for 15 letters. So we also ask: **what is left if we take away what everybody would guess?**

```python
for word in (*EASY_WORDS, email.split("@")[0].casefold()):
    if len(word) >= 3:
        rest = rest.replace(word, "")
return len(rest) < 8
```

`asha-library-2026` becomes `--2026`. That is too little. A password that only repeats one part, such as `sunshinesunshine`, is refused too. The line for it is a small trick: if you write such a text twice, you find it again in the middle.

```bash
uv run python -m lessons.lesson_65_login_guessing.step3_better
```

```text
Asha's password: None
Ben's password:  None
Ben himself, with the right password: welcome
'passwordpassword' is too easy: True
'asha-library-2026' is too easy: True
'a quiet reading room' is too easy: False
Tries in one day, with 10 requests each second: 864000
Tries in one day, for one address and account:  1445
```

Our small attacker gives up when it hears "please wait". A patient one tries again, and finds Asha's `passwordpassword` two minutes later. So the limit alone is not enough. We need the second defence too.

### What is not solved

- An attacker with 10,000 computers has 10,000 full buckets. That is why the first defence matters: with a good password, even that is far too little. And we must **notice** it, which is lesson 67.
- With IPv6, a home has billions of addresses. So our app counts such a home as **one** visitor (`one_visitor` in `app/limits.py`). You build this in the medium exercise.
- Our list of easy words is short. A large library compares with a list of millions of known passwords.
- Against stolen passwords from other websites, only a **second proof** really helps: a code from an app, or a **passkey** in the telephone (MFA, multi-factor authentication). At least for librarians, a real library should have it.
- `POST /members` says "a member with this email address exists already". So it betrays who is a member. The usual solution: always answer "we have sent you an email", and write the truth only in the mail. Our app does not send mail yet. So this stays open, and we write it down.
- People in one school share one address. If one of them guesses, the others wait as well.

## 6. Make it fast

This limit makes the login **faster** for everybody else. A refused try needs no Argon2, and so no 64 MB of memory (lesson 53). It still waits for one of the four seats, but it gives the seat back at once.

The last two lines above are a calculation, not a measurement: with only the general limit of lesson 52, one address could try 864,000 passwords in a day. Now it is 1,445 for each account.

The buckets are in the memory of **one** process. Two processes give the attacker twice as many tries. After a restart, all buckets are full. For our size, that is fine. Lesson 82 moves them into Redis, a common memory for many processes.

## 7. Trade-offs

| Way | Good | Bad |
|---|---|---|
| Lock the account | Simple, stops guessing | A weapon against the owner |
| Slow down address and account | The owner gets in | Weak against many computers |
| A picture puzzle (CAPTCHA) | Stops simple programs | Annoys people, and excludes some |
| Second proof (MFA, passkey) | By far the strongest | More work, and lost telephones |

Do not force people to change their password every three months. They only add a `1`. Change it when there is a reason.

## What changed in the Smart Library

- [app/limits.py](../../app/limits.py) has `LoginGuard` with both kinds of buckets. `POST /login` and `PUT /me/password` use it. After too many tries, the answer is 429 `too_many_tries` with `Retry-After`. It is the same for unknown email addresses.
- [app/passwords.py](../../app/passwords.py) has `is_too_easy`. Such a password gets a 422 `password_too_easy`.

## Checklist

- [ ] Tries are limited for each address **and** account, and for each address alone.
- [ ] Nobody can lock out somebody else.
- [ ] The count happens before the slow check.
- [ ] Easy passwords are refused. Long ones, and all letters, are welcome.
- [ ] The answers are the same for unknown members.
- [ ] Important accounts have a second proof.

## Remember

- Ask of every punishment: can an attacker trigger it against somebody else?
- Slow down the visitor, not the account.
- A long password can still be a bad one.
- A limit slows down. A second proof stops.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [OWASP Top 10:2025, A07 Authentication Failures](https://owasp.org/Top10/2025/A07_2025-Authentication_Failures/)
- [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
- [OWASP Credential Stuffing Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Credential_Stuffing_Prevention_Cheat_Sheet.html)
- [test_lesson.py](test_lesson.py) checks the claims.
