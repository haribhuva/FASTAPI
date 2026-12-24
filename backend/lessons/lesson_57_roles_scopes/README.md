# Lesson 57: Roles, and OAuth2 scopes

After this lesson you can separate members from librarians, and give a program only a part of your power.

## 1. The problem

Since lesson 54, we know who is asking. But Asha and Libby can still do the same things. Only Libby, the librarian, may delete books.

And Libby has a small program that counts the loans each night. It uses her login. If somebody steals this program, they can delete all the books.

## 2. First principles

| | **Role** | **Scope** |
|---|---|---|
| Belongs to | A person | A **token** |
| It says | "Libby is a librarian" | "with this token, one may only read loans" |
| Question | What may this person do at most? | What did this person allow the program to do? |

What counts is what **both** allow. A scope can only take something away. It never adds anything.

**In the library:** Libby has a key for every room. For the cleaner, she has a copy made that opens only the hall. Even if the cleaner's key says "all rooms", it must not open the safe if Libby herself may not go in there.

**Where this picture stops being accurate:** Libby's keys work until somebody takes them away. In our app, we can look again each time what Libby may do **today**.

**OAuth2** is an agreement about how a program gets such a token. A scope there is simply a word, such as `books:write`.

## 3. Make it work

For many apps, a role is enough. From [step1_works.py](step1_works.py):

```python
def get_librarian(name: Annotated[str, Depends(get_name)]) -> str:
    if roles[name] != "librarian":
        raise HTTPException(403, "Only librarians may do this")
    return name
```

One dependency builds upon the other (lesson 15): first "who?", then "may you?".

```bash
uv run python -m lessons.lesson_57_roles_scopes.step1_works
```

```text
nobody  401
asha    403
libby   204
```

## 4. Make it break

[app_with_scopes.py](app_with_scopes.py) gives out tokens with scopes. FastAPI has tools for that:

```python
get_token = OAuth2PasswordBearer(tokenUrl="token", scopes=SCOPES)


@app.delete("/books/{book_id}")
def remove_book(name: Annotated[str, Security(get_name, scopes=["books:write"])]): ...


def get_name(needed: SecurityScopes, token: Annotated[str, Depends(get_token)]): ...
```

- `OAuth2PasswordBearer` takes the token out of the header `Authorization: Bearer ...`. It also puts a button "Authorize" into `/docs`.
- `Security` is like `Depends`, but it can carry scopes.
- `SecurityScopes` tells the dependency which scopes this route needs.

FastAPI only carries the words around. **You** must compare them. In [step2_breaks.py](step2_breaks.py), somebody was careless twice:

```bash
uv run python -m lessons.lesson_57_roles_scopes.step2_breaks
```

```text
Asha asked nicely: 204
Libby has left:    204
```

1. A client writes into the login which scopes it wants. The app simply gave them. So Asha asked for `books:write`, and could delete books.
2. Libby does not work here any more. But her token still says `books:write`, and the app believes the token.

## 5. Make it right

From [step3_better.py](step3_better.py):

```python
MAY = {"member": set(), "librarian": {"books:write", "loans:read"}}


def grant(role, wanted):
    return sorted(set(wanted) & MAY[role])


def still_allowed(role, scopes):
    return scopes & MAY[role]
```

`&` between two sets gives what is in both. We use it twice: when the token is **made**, and each time when it is **used**.

```bash
uv run python -m lessons.lesson_57_roles_scopes.step3_better
```

```text
Asha, books:write:   403
Asha, own page:      200
report, all loans:   200
report, delete book: 403
Libby has left:      403
```

The report program gets only `loans:read`. If somebody steals this **token**, the books are safe. But if the program keeps Libby's password, a thief can ask for a stronger token. So a real program gets a login of its own, which may only have `loans:read`.

### How other websites use it

"Log in with your school account" uses OAuth2 as well. The important point: **the password goes only to the school**, and never to us.

```mermaid
sequenceDiagram
    participant A as Asha's browser
    participant L as Library
    participant S as School
    A->>L: log in with my school account
    L-->>A: please go to the school
    A->>S: password, and "yes, the library may see my name"
    S-->>A: a short code for the library
    A->>L: the code
    L->>S: the code, and a proof that it is really us
    S-->>L: a token with the scope "name"
```

This is called the *authorization code flow*. Do not build the school's side yourself. In our lesson, the client sends the password directly to `/token`. FastAPI uses this for `/docs`. The current rules for OAuth2 forbid this way, because the app sees the password. We use it here only to practise scopes.

## 6. Make it fast

Asking for the role each time costs a look into the database. In our library, the session is looked up anyway, and the same question brings the member with the role. So the price is zero. If the role stood only in a JWT, we would save the look, and Libby would stay a librarian until the token runs out.

## 7. Trade-offs

| Way | What it costs | When to use it |
|---|---|---|
| One column `is_librarian` | Nothing | Two kinds of people. Our library |
| Several roles with a table of rights | More rules, more tests | Members, helpers, librarians, directors ... |
| Scopes | Tokens for programs, and pages to give them out | If **other** programs work in the name of your members |

FastAPI's own documentation says that scopes are often too much. Begin with a role.

**Hiding a button is no protection.** The frontend may hide "Delete" from Asha. But she can send the request with `curl`. The API must check it.

## What changed in the Smart Library

- `Member` has a column `is_librarian`. Migration 0004 sets it to false for all old members.
- [app/login.py](../../app/login.py) has two dependencies: `CurrentMember` and `Librarian`. Adding, changing and deleting books, looking at members, and taking books back is only for librarians.
- How do you become the first librarian? Not through the API. Whoever has access to the server runs: `uv run python -m app.make_librarian asha@example.com`
- [app/test_permissions.py](../../app/test_permissions.py) has a list of **all** routes that `/docs` shows, and who may use them. If somebody adds a route and forgets this list, a test fails.

## Remember

- 401: I do not know you. 403: I know you, and you may not.
- A scope can only take away.
- Never give the scopes that a client asks for without looking at the role.
- Check on the server, and check with the role of today.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/fastapi/docs/en/docs/advanced/security/oauth2-scopes.md`
- [RFC 9700, section 2.4](https://datatracker.ietf.org/doc/html/rfc9700#section-2.4), about sending passwords to other apps
- [test_lesson.py](test_lesson.py) checks the claims.
