# Lesson 69: API Security Top 10 check

After this lesson you can check a whole API against a list, and close the three risks we have not met yet.

> Demonstrate this only against your own local app.

## 1. The problem

You have repaired one hole after another. Is that all? You do not know. You repaired what you **thought of**.

Asha uses the friendly API of a colleague. She looks at her own profile, and finds a field `password_hash`. She sends her profile back with one more field, `"is_librarian": true`. It works.

## 2. First principles

Nobody can think of everything. Pilots cannot either. That is why they read a **list** before each start, also after 20 years.

OWASP has a second list, only for APIs. An API is different from a web page: it has no buttons that hide something. Whoever knows the address can send **everything**.

**In the library:** in the evening, somebody goes through the house with a sheet: windows, back door, cellar, lights. Not because they are stupid, but because everybody forgets something on the hundredth evening.

**Where this picture stops being accurate:** a house has the same doors every evening. An API gets new ones each month. So the best parts of the list are **tests** that run by themselves.

### The list, and where we are

| # | Risk | In other words | Our answer |
|---|---|---|---|
| 1 | Broken Object Level Authorization | A foreign loan | Lesson 58 |
| 2 | Broken Authentication | Guessing at the login | Lessons 53, 54, 65 |
| 3 | **Broken Object Property Level Authorization** | One **field** too many | **Now** |
| 4 | Unrestricted Resource Consumption | Too much, too large, too often | Lessons 44, 46, 52 |
| 5 | Broken Function Level Authorization | A route for librarians only | Lesson 57 |
| 6 | Unrestricted Access to Sensitive Business Flows | 40 exam books | Lesson 64 |
| 7 | Server Side Request Forgery | Our server as a messenger | Lesson 59 |
| 8 | Security Misconfiguration | Wrong settings | Lessons 51, 60 |
| 9 | **Improper Inventory Management** | Forgotten routes | **Now** |
| 10 | **Unsafe Consumption of APIs** | Blind trust in partners | **Now** |

## 3. Make it work

[step1_works.py](step1_works.py) is short, and very comfortable. A row goes out as it is, and what comes in is written into the row.

```bash
uv run python -m lessons.lesson_69_api_top10.step1_works
```

```text
Asha B.
{'isbn': '978', 'title': 'Dune', 'pages': 412}
```

The second line is a book. Its facts come from **another** service on the internet (a pretended one, in this lesson).

## 4. Make it break

```bash
uv run python -m lessons.lesson_69_api_top10.step2_breaks
```

```text
too much in the answer: {'id': 1, 'name': 'Asha', 'password_hash': '$argon2id$secret', 'is_librarian': False}
Asha is a librarian now: True
a forgotten route, no login: 1 member
from the other service: -5 pages, 400000 letters
```

1. **A field too many, going out.** `as_dict` sends all columns. When somebody adds a column next year, it goes out as well.
2. **A field too many, coming in.** The loop writes every field that the visitor sends. This is called **mass assignment**. "But the page has no such field" does not help. Asha does not use the page.
3. **A forgotten route.** `/v0/members` should have been deleted last month. It has no login. Nobody repairs it, because nobody remembers it.
4. **A partner who was attacked.** We check every visitor, but we believed the other service. It sent -5 pages, and a title with 400,000 letters.

```bash
TRY=step1_works uv run pytest lessons/lesson_69_api_top10
```

```text
5 failed, 1 passed
```

## 5. Make it right

From [step3_better.py](step3_better.py).

**One model for the way out, and one for the way in.** (You have done this since lesson 11. Now you see from what it has protected you.)

```python
class PublicMe(BaseModel):
    """What goes out. A new column in the table does not appear here by itself."""

    id: int
    name: str


class ChangeMe(BaseModel):
    """What may come in. Everything else is refused."""

    model_config = ConfigDict(extra="forbid")
    name: ...
```

Both are allow-lists. A new column is **not** in the answer until somebody writes it down.

**An inventory.** We write down which routes there are, and a test compares:

```python
def test_we_know_all_our_routes() -> None:
    assert routes == INVENTORY
```

Whoever adds or forgets a route sees a red test. (A route with `include_in_schema=False` is not in this list. The real app has one more test for that.) For old versions of an API, also write down **when** they end, and tell the people who use them. There is a header for that, `Sunset`.

**A partner is a visitor too.** We check the answer as if a stranger had typed it:

```python
try:
    facts = BookFacts.model_validate_json(ask_service(isbn).content)
except (httpx2.HTTPError, ValidationError) as error:
    raise HTTPException(502, "The book service gave no useful answer") from error
```

502 means: "I asked somebody else, and got no useful answer." In a real app, also limit the size, the time and the redirects, as in lesson 59.

```bash
uv run python -m lessons.lesson_69_api_top10.step3_better
```

```text
the answer: {'id': 1, 'name': 'Asha'}
librarian? 422
the old route: 404
a good book: {'title': 'Dune', 'pages': 412}
an evil book: {'detail': 'The book service gave no useful answer'}
```

## 6. Make it fast

Fewer fields also mean smaller answers. We did not measure it here.

And the list itself saves time: ten questions, again before each larger release. The tests among them cost seconds.

## 7. Trade-offs

- **Separate models** are more to write. In return, the table can change without changing the API.
- **`extra="forbid"`** refuses unknown fields. That is strict for old apps that still send a field from last year. For new APIs it is right. For very old ones, ignoring is sometimes kinder. **Writing** unknown fields is always wrong.
- **A list** is a beginning, not a proof. It contains what is common. What is special about **your** app is found by the threat model (lesson 64).

## What changed in the Smart Library

We went through all ten lines with the real app. Three tests are new in [app/test_permissions.py](../../app/test_permissions.py) and stay for ever:

- No route is hidden from `/docs`, and so from our list.
- All routes are in the list of permissions (since lesson 57).
- No answer has a field named `password`, `password_hash`, `fingerprint` or `key`, also not deep inside. An answer without a model makes this test red as well, because it could contain anything.

The app asks no other service yet. This changes in part F, when it talks to an AI model. Then remember line 10.

What is still **open** in our app, written down on purpose:

| Open | Why | When |
|---|---|---|
| No second proof at the login | Needs an app or mail | Before a real library uses it |
| Joining betrays whether an email address is known | We send no mail yet | The same |
| Limits and alarms count for each process alone | No common memory yet | Lesson 72 |
| No HTTPS yet | Your own computer does not need it | Lesson 79 |

## Checklist

- [ ] Go through all ten lines, for each new version.
- [ ] Each model for the way in refuses unknown fields.
- [ ] Each route has a model for the way out.
- [ ] There is a list of all routes and versions, and a test for it.
- [ ] Data from partners is checked like data from visitors.
- [ ] What stays open is written down, with a name and a date.

## Remember

- An API has no buttons. Whoever knows the address can send everything.
- Allow-lists, for the way in **and** for the way out.
- You cannot protect a route that you have forgotten.
- A partner is a visitor too.

Now try the [exercises](EXERCISES.md). Then comes [Checkpoint D](../checkpoint_d/README.md), the end of this part.

## Sources and checks

- [OWASP API Security Top 10 (2023)](https://owasp.org/API-Security/editions/2023/en/0x11-t10/)
- [Broken Object Property Level Authorization](https://owasp.org/API-Security/editions/2023/en/0xa3-broken-object-property-level-authorization/)
- [Improper Inventory Management](https://owasp.org/API-Security/editions/2023/en/0xa9-improper-inventory-management/)
- [Unsafe Consumption of APIs](https://owasp.org/API-Security/editions/2023/en/0xaa-unsafe-consumption-of-apis/)
- `reference/fastapi/docs/en/docs/tutorial/response-model.md`
- [test_lesson.py](test_lesson.py) checks the claims.
