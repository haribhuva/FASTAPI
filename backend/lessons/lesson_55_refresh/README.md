# Lesson 55: Refresh tokens, and really logging out

After this lesson you can keep people logged in for weeks, and still stop a thief.

## 1. The problem

A JWT cannot be ended (lesson 54). So it should be short, for example five minutes. But nobody wants to type a password every five minutes.

And there is a second question. Asha has lost her telephone. How does she log out there?

## 2. First principles

Use **two** tokens:

| | **Access token** | **Refresh token** |
|---|---|---|
| What it is for | Every request | Only to get a new access token |
| How long | Minutes | Weeks |
| What it is | A JWT. No list is needed | A random number. It **is** in our list |
| If it is stolen | Bad for a few minutes | Bad for weeks. So we must notice it |

```mermaid
sequenceDiagram
    participant A as Asha's app
    participant L as Library
    A->>L: password
    L-->>A: access token (5 minutes) and ticket 1
    A->>L: many requests with the access token
    Note over A,L: five minutes later
    A->>L: ticket 1
    L-->>A: new access token and ticket 2. Ticket 1 is used up
```

**In the library:** you get a day card for the doors, and a small ticket for the office. Each morning, you give the office your ticket. You get a new day card, and a **new** ticket. If a ticket comes a second time, somebody has a copy.

**Where this picture stops being accurate:** the office cannot see who has the copy. It only knows that there are two. So it closes the door for both.

## 3. Make it work

[step1_works.py](step1_works.py) saves a fingerprint of the refresh token, and gives a new access token whenever the ticket is shown.

```bash
uv run python -m lessons.lesson_55_refresh.step1_works
```

```text
access token says: 1
after five minutes, a new one says: 1
```

## 4. Make it break

A thief copies the ticket from Asha's laptop.

```bash
uv run python -m lessons.lesson_55_refresh.step2_breaks
```

```text
day  1: Asha gets a paper for 1, the thief for 1
day 10: Asha gets a paper for 1, the thief for 1
day 29: Asha gets a paper for 1, the thief for 1
Did anybody notice? No.
```

The ticket works for both, for a whole month, until its end date.

## 5. Make it right

[step3_better.py](step3_better.py): each ticket works **once**. This is called **rotation**.

```python
take = (
    update(RefreshToken)
    .where(RefreshToken.fingerprint == fingerprint(old))
    .where(RefreshToken.used.is_(False), RefreshToken.ends_at > at)
    .values(used=True)
    .returning(RefreshToken.member_id, RefreshToken.family)
)
row = session.execute(take).one_or_none()
if row is None:
    end_family_of(session, old)
    raise PleaseLogInError
```

- We look and mark in **one** step, as with the last copy in lesson 39. `returning` gives us columns of the changed row.
- All tickets from one login belong to one **family**.
- If a used ticket comes again, there are two people with it. We cannot know who is the honest one. So the whole family ends.
- `lock_family` (at the top of `refresh`) locks all rows of the family with `FOR UPDATE` (lesson 39). Without it, a thief who is quick enough could get a new ticket in the same moment in which we delete the family.

```bash
uv run python -m lessons.lesson_55_refresh.step3_better
```

```text
Asha gets a paper for 1 and a new ticket
the thief must log in with the password
Asha must log in with the password
```

Asha is annoyed for a moment. The thief is out, because they do not know the password.

### Revocation

To take a token back is called **revocation**. With a list, it is easy: delete lines.

| Event | What to delete |
|---|---|
| Logout | This family |
| "Log out everywhere", or a lost telephone | All families of this member |
| New password | All families. Perhaps the old password was stolen |

One gap remains: an access token that was given out already is valid until its five minutes are over. If that is too long, you must look into a list with each request. Then you have a session again.

## 6. Make it fast

With an access token of five minutes, the list is asked once in five minutes, and not with every request. That is the whole gain. In lesson 54, one look needed about 2 ms. Our library has one database, and asks it for nearly every page anyway. So we do not need this gain.

## 7. Trade-offs

| Way | What it costs | When to use it |
|---|---|---|
| Session in a cookie | One look into the list for each request | One app, in a browser |
| Short JWT and a rotating ticket | Two tokens, more code in every client | Mobile apps, many services |
| Ticket without rotation | Nobody notices a thief | Never for apps in a browser or on a telephone |

A cost of rotation: the network breaks just when the new ticket is on its way. Then the honest app sends the old one again, and is logged out. Some systems accept the old ticket for a few more seconds. That is more comfortable, and a little less safe.

## What changed in the Smart Library

We stay with sessions, because we have one app and one database. But revocation is important for us too:

- `DELETE /me/sessions` logs out everywhere.
- `PUT /me/password` changes the password, ends **all** sessions, and starts a new one for this device.

## Remember

- Short for the work, long for the renewal. And the long one is in a list.
- Each ticket works once. A second use means: there is a copy.
- A new password must end all old logins.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [RFC 9700, section 2.2.2](https://datatracker.ietf.org/doc/html/rfc9700#section-2.2.2): refresh tokens for apps that cannot keep a secret must be rotated, or bound to their sender
- `reference/sqlalchemy/doc/build/orm/queryguide/dml.rst`, about `returning`
- [test_lesson.py](test_lesson.py) checks the claims.
