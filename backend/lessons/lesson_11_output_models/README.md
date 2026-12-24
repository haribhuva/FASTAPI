# Lesson 11: Separate input and output models

After this lesson you can stop private facts from leaking out, and stop visitors from setting facts that are
not theirs to set.

## 1. The problem

A visitor joins the library. They give a name, an email address and a password. The library also notes
something about each member: is this person a librarian?

Now think about three different moments:

- **What may a visitor send?** A name, an email and a password. Not "I am a librarian".
- **What do we keep?** All of it.
- **What may others see?** Perhaps only the name.

These are three different lists. If we use one form for all three, something private gets out, or something
false gets in.

## 2. First principles

A piece of data crosses a border twice: once on the way **in**, and once on the way **out**. Each border needs
its own list of what may pass.

There are two ways to write such a list:

- **"Everything except..."** You name what is forbidden. If you add a new private fact next year and forget to
  forbid it, it leaks.
- **"Only these..."** You name what is allowed. If you forget something, it stays **hidden**. Somebody
  complains, and you add it.

The second way fails safely. It is called an **allow list**.

```mermaid
flowchart LR
    A["Visitor sends<br/>NewMember"] --> B["Library keeps<br/>StoredMember"]
    B --> C["Others see<br/>PublicMember"]
```

**In the library:** the joining form, the file in the locked cabinet, and the name on the notice board are three
different papers.

**Where this picture stops being accurate:** a clerk might notice a password on the notice board. A program
publishes whatever you tell it to, every time.

## 3. Make it work

From [step1_works.py](step1_works.py):

```python
class NewMember(BaseModel):
    """What a visitor sends to join."""

    name: str
    email: str
    password: str


class PublicMember(BaseModel):
    """What everybody may see."""

    id: int
    name: str


@app.post("/members", status_code=201)
def join(new_member: NewMember) -> PublicMember:
    return PublicMember(id=1, name=new_member.name)
```

The parameter's type hint is the list for the way **in**. The type hint after `->` is the list for the way
**out**.

```bash
uv run uvicorn lessons.lesson_11_output_models.step1_works:app --reload
```

Use `POST /members` at http://127.0.0.1:8000/docs, and send:

```json
{"name": "Asha", "email": "asha@example.com", "password": "not-a-real-password"}
```

The answer is `{"id":1,"name":"Asha"}`. The email and the password went in, and did not come out. This small app
always answers with the number 1, because it does not save anything yet.

Press Ctrl+C to stop the server.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) saves typing. It uses **one** model everywhere:

```python
class Member(BaseModel):
    id: int = 0
    name: str
    email: str
    password: str
    is_librarian: bool = False
```

`bool` is Python's type for `True` or `False`.

```bash
uv run uvicorn lessons.lesson_11_output_models.step2_breaks:app --reload
```

First send Asha's details again, as above. Then a visitor called Mallory joins, and adds one more field:

```json
{"name": "Mallory", "email": "mallory@example.com", "password": "not-a-real-password", "is_librarian": true}
```

**Failure 1: something false gets in.** The answer contains `"is_librarian":true`. Mallory has just made
themselves a librarian. We never asked for that field, but it is in the model, so the model accepts it. This attack
is called **mass assignment**.

**Failure 2: something private gets out.** Visit http://127.0.0.1:8000/members, as any visitor could:

```json
[{"id":1,"name":"Asha","email":"asha@example.com","password":"not-a-real-password","is_librarian":false}, ...]
```

Every member's password, for everybody. There was no error, and the status is 200.

Many people use one password in several places. So this leak could open their email or their bank too.

Press Ctrl+C to stop the server.

## 5. Make it right

[step3_better.py](step3_better.py) has three models: `NewMember`, `StoredMember` and `PublicMember`.

### The way in

`NewMember` has **no** `is_librarian`, and it refuses unknown fields with `extra="forbid"`, as in lesson 10. The
library decides who is a librarian.

It has no `id` either. A visitor could choose a number that belongs to somebody else.

### The way out

```python
@app.get("/members", response_model=list[PublicMember])
def list_members() -> list[StoredMember]:
    """Show the members, with only their public facts."""
    return MEMBERS
```

The function returns full records. `response_model` tells FastAPI what may go out. FastAPI matches the
fields **by name**. It copies only the fields of `PublicMember` into the answer, and drops the rest.

`list[PublicMember]` is the same form as in a type hint. Here we hand it to the decorator as a value.

**Why did step 1 not need `response_model`?** There we built a `PublicMember` ourselves, so the hint after `->` was both
the truth and the list. Here the function returns `StoredMember` records, so the two differ. The hint stays honest, and
`response_model` holds the list. If there is no `response_model`, FastAPI uses the hint after `->`.

### A password that hides itself

```python
password: Annotated[SecretStr, Field(min_length=12, max_length=128)]
```

Data can also leak through a log. **`SecretStr`** is a Pydantic type that hides its value when it is printed. You
import it from `pydantic`. To see it work, write `print(member)` just above `return member` in the function `join`, and
let Asha join. The terminal shows:

```text
id=1 name='Asha' email='asha@example.com' password=SecretStr('**********') is_librarian=False
```

**This is not enough to store a password safely.** The real value is still inside. Lesson 53 shows how to keep a form of
it that cannot be turned back.

### Try it

```bash
uv run uvicorn lessons.lesson_11_output_models.step3_better:app --reload
```

| We do | Status | Answer, or its message |
|---|---|---|
| Asha joins | 201 | `{"id":1,"name":"Asha"}` |
| Mallory joins with `"is_librarian": true` | 422 | `Extra inputs are not permitted` |
| Anyone visits `/members` | 200 | `[{"id":1,"name":"Asha"}]` |

**Why it works:** each border has its own allow list. If you add a private field to `StoredMember` next year, it stays
hidden until you add it to `PublicMember` too.

**Take care with a 422.** It repeats what was sent. If a password is too short, the answer contains that password. If a
field such as `name` is missing, the answer repeats the **whole body**, even with a perfectly good password. `SecretStr`
does not stop this. The answer goes back only to its sender, but never write such answers in a log.

Press Ctrl+C to stop the server.

## 6. Make it fast

We skip this step. A smaller answer is a little quicker to send, as lesson 7 showed. But here the reason is safety, not
speed.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| Three models | More code, and some fields are written several times | When nothing is private and the library sets nothing itself. One model may be enough |
| `response_model` | FastAPI checks and copies each answer. A model after `->` costs the same | Very large answers, if you have measured a problem |
| Building `PublicMember` yourself, as in step 1 | You also write the copying yourself | When there are many fields. Then `response_model` is shorter |

## What changed in the Smart Library

[app/main.py](../../app/main.py) now has members:

| Request | What it does |
|---|---|
| `POST /members` | Joins the library, with a name and an email |
| `GET /members/1` | Shows one member's public facts: the number and the name |

Start it with `uv run uvicorn app.main:app --reload`. Join first, with this JSON:

```json
{"name": "Asha", "email": "asha@example.com"}
```

Then visit http://127.0.0.1:8000/members/1. Do not send a password here: the app refuses it as an unknown field. There is
also no list of all members. Press Ctrl+C when you finish.

In the app, `StoredMember` starts from `NewMember`, so we do not write the same fields twice. That is fine, because we
keep everything that was sent. But `PublicMember` must start from `BaseModel`. If it started from a stored model, every
private field would come with it.

The app checks only the **length** of the email, not that it is a real address.

There is no password yet, on purpose. We will not store one until we can do it safely, in lesson 53.

There is still a gap. Anybody can add books, because the app does not know who is asking. Part D repairs that.

## Remember

- In, kept and out are three different lists.
- Write "only these", never "everything except".
- Never return your stored model without a `response_model`.
- A visitor must never set their own powers.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/fastapi/docs/en/docs/tutorial/response-model.md`, about filtering answers
- `reference/fastapi/docs/en/docs/tutorial/extra-models.md`, about several models for one thing
- OWASP API Security Top 10, 2023: item API3, Broken Object Property Level Authorization, covers both failures. OWASP is a
  group that publishes lists of common security mistakes. Lesson 69 returns to it.
- All answers came from real runs. [test_lesson.py](test_lesson.py) checks them. You do not need to read it yet.
