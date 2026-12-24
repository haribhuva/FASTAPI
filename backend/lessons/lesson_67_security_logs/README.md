# Lesson 67: A09 Security Logging and Alerting Failures

After this lesson your app notices an attack, and its log betrays nobody.

> Demonstrate this only against your own local app.

## 1. The problem

Somebody tries passwords for Ben's account, every night, for three weeks. Then one works.

Later, you look into the log. Everything is there, line by line. **Nobody has read it.**

And you find something else in the log: `password='a quiet reading room'`. Everybody who may read the log can now be Asha.

## 2. First principles

A log has two jobs in security, and both can go wrong:

- **Too little**: an attack leaves no trace, or nobody notices the trace.
- **Too much**: the log itself becomes a treasure. It is copied, sent to other services, and kept for months. Often more people may read it than the database.

So we need three things:

1. **Events**, with a fixed name, such as `login_failed`. A program can count them.
2. **No secrets.** Our own number for a member is enough: `member=2`.
3. **A bell.** A log that nobody reads is only a diary. If something comes too often, the app must call somebody.

**In the library:** the porter writes into a book: "10:05, wrong key at door 2." Not: "10:05, wrong key, and it looks like this." After the tenth wrong key in five minutes, the porter does not write. The porter **telephones**.

**Where this picture stops being accurate:** the porter knows what is strange. A program knows only the number that you gave it. If it is too low, the bell rings all the time, and soon nobody listens.

## 3. Make it work

[step1_works.py](step1_works.py) writes everything down. That is comfortable when you look for a mistake.

```bash
uv run python -m lessons.lesson_67_security_logs.step1_works
```

```text
INFO login email='asha@example.com' password='a quiet reading room'
welcome
```

## 4. Make it break

In [library.py](library.py) is a short morning. Asha is in a hurry, and types her password into the field for the **email address**. Then she logs in correctly. After that, somebody tries 40 passwords for Ben, within ten minutes.

```bash
uv run python -m lessons.lesson_67_security_logs.step2_breaks
```

```text
lines in the log:             42
lines with Asha's password:   2
did anything ask for help?    no
```

Two lines with her password. One comes from the field for the password. If you delete that field from the log, the second one is **still there**, because it was in the field for the email address. So: do not write what a visitor has **typed**.

```bash
TRY=step1_works uv run pytest lessons/lesson_67_security_logs
```

```text
3 failed, 2 passed
```

## 5. Make it right

### Events without secrets

A log line has a **level**. It says how important the line is: `INFO` (normal), `WARNING` (look at it some time), `ERROR` (something is broken), `CRITICAL` (now!). From [step3_better.py](step3_better.py):

```python
def login_failed(self, email: str, now: float) -> None:
    # Our own number for the member, or nothing. Never what the visitor typed.
    member = MEMBERS.get(email, "unknown")
    logger.warning("login_failed member=%s", member)
    if self.bell.rings(now):
        logger.critical("ALARM: 10 failed logins within 5 minutes")
```

### The bell

```python
self.times.append(now)
while self.times[0] <= now - self.seconds:
    self.times.popleft()
if len(self.times) < self.count or now < self.quiet_until:
    return False
self.quiet_until = now + self.seconds
return True
```

`times` is a **deque**, a list that is quick at both ends. New times come in at the right, and old ones go out at the left. So it always holds the last five minutes. After ringing, the bell is quiet for five minutes. One call is enough to wake somebody.

```bash
uv run python -m lessons.lesson_67_security_logs.step3_better
```

```text
WARNING login_failed member=unknown
INFO login_ok member=1
WARNING login_failed member=2
...
WARNING login_failed member=2
CRITICAL ALARM: 10 failed logins within 5 minutes
WARNING login_failed member=2
```

### Where does the bell ring?

Here, it is only a line in the log with the level `CRITICAL`. In a real library, a program outside of the app watches for it, and sends a message to a telephone. It should be **outside**, because an app that has crashed rings no bells. We come to such programs in lesson 77.

And somebody must know what to do then. Write it down **before**: who is called, how do we close an account, whom must we tell?

### A log can be changed

An attacker who is in the server also deletes the lines about themselves. So send the log to another computer at once, where the app may only **add** lines.

### The secret that hides in an error

In lesson 47, we told SQLAlchemy not to show values. But PostgreSQL itself writes a second line:

```text
duplicate key value violates unique constraint "uq_members_email"
DETAIL:  Key (email)=(asha@example.com) already exists.
```

If such an error is a surprise, Uvicorn writes the whole text into the log. So our app now has a **filter** for it. It replaces everything after `DETAIL:` by `(hidden)`. The first line still says what happened.

This is a net with holes: another message could show a value too. The best protection is still that surprises are rare, and that few people may read the log.

## 6. Make it fast

One line for each login is nothing compared with Argon2. We did not measure it. But think of two things:

- **Do not note everything.** 100 events of ten kinds are read. 10 million lines are not, and storage costs money.
- **The bell keeps little.** In our app, it remembers at most 30 times for each kind of event, however long the attack lasts.

## 7. Trade-offs

- **A sensitive bell** finds small attacks, and wakes you for nothing. **A deaf one** lets you sleep, also during the attack. Begin with a number a little above your normal day, and correct it.
- **Keep logs long**, and you can look back when you notice something after weeks. Keep them short, and less can be stolen. Many choose between one month and one year. Personal data in logs also falls under the laws for data protection.
- An email address in the log would be comfortable. The number needs one question more to the database, and protects everybody in the log.

## What changed in the Smart Library

- [app/security_log.py](../../app/security_log.py) writes `login_ok`, `login_failed`, `login_blocked`, `password_changed`, `not_allowed`, `foreign_page` and `became_librarian`, with the number of the member, if we know it, and nothing more. For four of them, there is an alarm.
- [app/README.md](../../app/README.md) starts Uvicorn with `--no-access-log`. Uvicorn's own line shows the whole address, with everything after the `?`, such as `?word=divorce`. Our line from lesson 50 shows only the path.
- Each line has the number of the request in it (lesson 50). So you find everything that belongs together.
- [app/request_facts.py](../../app/request_facts.py) hides the `DETAIL` of PostgreSQL. We tried it with a real server and a real double email address: the address was not in the log.
- [app/test_security_log.py](../../app/test_security_log.py) looks for the password and the email address in the whole log.

This answers the open question from lesson 65: many computers against one account. The limit does not see them. The bell does, if 30 logins fail within five minutes. And a **patient** attacker, who stays below that? For them, there is a second count: 50 failed logins for **one** member in one day. Somebody with one try each hour is still not seen. A bell has always such a border.

Each process counts for itself, as with the buckets.

## Checklist

- [ ] Logins, refusals and changes of rights leave an event with a fixed name.
- [ ] No passwords, tokens, cookies or typed texts. A test looks for them.
- [ ] An alarm reaches a person, and this person knows what to do.
- [ ] The log is copied to another computer.
- [ ] It is written down how long logs are kept.

## Remember

- A log without a bell is a diary.
- Write what happened, and not what was typed.
- The log is often easier to read than the database. So treat it as data that can be stolen.
- Try your alarm, before you need it.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [OWASP Top 10:2025, A09 Security Logging and Alerting Failures](https://owasp.org/Top10/2025/A09_2025-Security_Logging_and_Alerting_Failures/)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
- [Python: logging](https://docs.python.org/3/library/logging.html)
- [test_lesson.py](test_lesson.py) checks the claims.
