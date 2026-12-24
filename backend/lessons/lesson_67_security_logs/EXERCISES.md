# Lesson 67: Exercises

## Easy: may this be in the log?

1. `login_failed member=2`
2. `reset link: https://library.example/reset?token=8f3a...`
3. `GET /books?word=divorce member=2`
4. `became_librarian member=7`

## Medium: a bell for each member

40 wrong tries, spread over 40 members, are perhaps a normal Monday. 40 for **one** member are not.

In `my_bells.py`, write a class `MemberBells` with `note(member_id: int, now: float) -> bool`. It has an own `Bell(count=5, seconds=300)` for each member, and returns whether the bell of this member rings.

A collection that grows for ever is dangerous too. So keep at most 1,000 members. If there are more, forget the one that has been quiet for the longest time. (Hint: in lesson 52, `Buckets` does this with a dictionary.)

```bash
uv run pytest lessons/lesson_67_security_logs/test_my_bells.py
```

## Hard: a net for secrets

Somebody will write a secret into the log by mistake. In `my_net.py`, write a `logging.Filter` called `HideSecrets`. It replaces in each line:

- what comes after `password=`, `token=` or `cookie=`, up to the next space, or the whole text in quotes
- every email address

by `(hidden)`. Hint: `record.getMessage()` gives the finished text. Then set `record.msg` to the new text, and `record.args` to `()`.

Test it with three evil lines and one good line. Then find a secret that your net does **not** catch.

## Quiz

1. Why is a log without an alarm not enough?
2. Why do we not write the email address when a login fails?
3. Why does the bell stay quiet for a while after ringing?
4. Why should the log be copied to another computer?
5. Why is a filter for secrets only a second wall?
