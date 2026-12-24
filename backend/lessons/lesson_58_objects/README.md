# Lesson 58: Permissions for single objects

After this lesson you can stop one member from reading the loans of another.

## 1. The problem

Asha is logged in, and looks at her loan. The address is `/loans/1`. She is curious, and types `/loans/2`.

She sees that Ben has borrowed "Divorce Law". Nobody else should know that. Asha is no hacker. She only changed one digit.

## 2. First principles

We have asked two questions so far: "who are you?" and "may people like you use this route?" Now there is a third one:

> Does **this** thing belong to **you**?

The first two can be answered at the door. The third one can only be answered when we know which loan it is. So no middleware and no role can do it for us.

This mistake is number 1 in OWASP's list for APIs. It is called **Broken Object Level Authorization**. It is so common because the page looks completely right. A normal test with one member never finds it.

**In the library:** the number of your coat is 41. You ask for number 42. A good clerk does not only look whether coat 42 exists. The clerk looks whether it is **yours**.

**Where this picture stops being accurate:** a clerk remembers faces, and becomes suspicious after the third coat. A program answers a thousand times in the same friendly way.

## 3. Make it work

From [step1_works.py](step1_works.py). There is a login, and a 404 for a missing loan:

```python
@app.get("/loans/{loan_id}")
def show_loan(loan_id: int, me: Me, db: Db) -> str:
    loan = db.get(Loan, loan_id)
    if loan is None:
        raise HTTPException(404, "Loan not found")
    return loan.title
```

```bash
uv run python -m lessons.lesson_58_objects.step1_works
```

```text
not logged in: 401
Asha, loan 1:  Dune
```

It looks good. Can you see what is missing? `me` is there, but nobody **uses** it.

## 4. Make it break

```bash
uv run python -m lessons.lesson_58_objects.step2_breaks
```

```text
Asha reads: ['Dune', 'Divorce Law', 'Emma', 'Living Sober']
```

A loop from 1 to 99, with a normal login. All loans of all members.

## 5. Make it right

Put the owner **into the question** to the database. From [step3_better.py](step3_better.py):

```python
def visible_loans(me: Member) -> Select[tuple[Loan]]:
    """The one place that knows who may see which loan."""
    question = select(Loan)
    return question if me.is_librarian else question.where(Loan.member_id == me.id)


loan = db.scalars(visible_loans(me).where(Loan.id == loan_id)).one_or_none()
if loan is None:
    raise HTTPException(404, "Loan not found")
```

- **One place** has the rule. The list, the single loan and the return all begin with `visible_loans(me)`. If a new route forgets it, you see that at once.
- **404, and not 403.** A 403 would say: "this loan exists, but it is not yours." So Asha could still count how many loans there are.
- **Changing and deleting** need the same rule. Many apps protect the reading, and forget the rest.

```bash
uv run python -m lessons.lesson_58_objects.step3_better
```

```text
Asha reads:  ['Dune', 'Emma']
Libby reads: ['Dune', 'Divorce Law', 'Emma', 'Living Sober']
Asha, loan 2: 404 {"detail":"Loan not found"}
Asha, loan 999: 404 {"detail":"Loan not found"}
```

A loan of somebody else and a missing loan look exactly the same.

### "But we use random numbers!"

Some people replace `/loans/2` by `/loans/7f3a9c...`. Nobody can guess that. It is a useful **second** lock, but not the first one. Such addresses stand in the history of a browser, in logs, and in forwarded mails. The question "is it yours?" must still be asked.

### Whoever writes the owner, decides the owner

Look at the body of a request, too:

```json
{"member_id": 2, "stars": 1, "comment": "Terrible"}
```

If the app takes `member_id` from here, Asha writes a review in Ben's name. **Take the owner from the session, never from the request.**

## 6. Make it fast

One could first load the loan, and then compare the owner in Python. That works too. But in the question itself, it costs nothing extra: [test_lesson.py](test_lesson.py) counts two questions for each request. One asks who is asking, and one asks for the loan. For the list, there is an index on `member_id` since lesson 41.

## 7. Trade-offs

| Way | What it costs | Remark |
|---|---|---|
| The rule inside the question | You must build every question upon it | Foreign rows never leave the database |
| Load first, compare then | Easy to forget once | Fine for complicated rules |
| Rules in PostgreSQL itself (row level security) | Difficult to test and to understand | A second wall for very sensitive data |

404 or 403? Take 404 if even the **existence** is private. Take 403 if everybody can know that the thing exists, and a clear message helps.

## What changed in the Smart Library

- `GET /loans` shows members only their own loans, and librarians all of them.
- `POST /loans`: members borrow only for themselves. Librarians lend to everybody.
- `POST /books/{book_id}/reviews` has no `member_id` in the body any more. The session says who is writing.
- The `Idempotency-Key` from lesson 40 belongs to a member now. Before, Asha could have used Ben's key, and would have got **his** answer.
- [app/test_permissions.py](../../app/test_permissions.py) has the attacker's tests.

## Remember

- Three questions: who are you, may you use this route, and **is this yours**?
- Put the owner into the question to the database.
- The owner comes from the session, and never from the request.
- Test with **two** members. The second one is the attacker.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [OWASP: Broken Object Level Authorization](https://owasp.org/API-Security/editions/2023/en/0xa1-broken-object-level-authorization/)
- [test_lesson.py](test_lesson.py) checks the claims.
