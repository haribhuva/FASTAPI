# Lesson 81: Services and repositories (optional)

After this lesson you can decide whether your app needs another layer, and recognise layers that only cost time.

## 1. The problem

The library has a new rule: nobody may have more than two books. You write it into the route `POST /loans`, and test it. Done.

A week later, a member has five books. How?

There is a night job that lends reserved books. It cannot call a route, so somebody had **copied** the code. The copy does not know the new rule.

Another team has read about "clean architecture". To show one book, their app goes through a controller, a manager, a service, a repository and a mapper. To add one field, they change seven files.

Both have the same question: **where does a rule live?**

## 2. First principles

A piece of code has **reasons to change**. In our route, there are three:

1. The **web** changes: another address, another status.
2. The **rules** change: three books instead of two.
3. The **storage** changes: another table, another question.

A **layer** is a border between such reasons. Three names are often used:

- **Route**: reads the request, makes the answer. It knows HTTP.
- **Service**: knows the rules. It does not know HTTP.
- **Repository**: asks the database, and nobody else does. Its name comes from a store in which one keeps things.

A border is useful if something really has to cross it in **two** ways: two callers for one rule, for example. Otherwise it is only a corridor through which everybody must walk.

**In the library:** the rule "at most two books" stands in the house rules, on **one** sheet. The counter and the night watch both read it. If each had their own sheet, one would soon be old.

**Where this picture stops being accurate:** a sheet costs nothing. Each layer in code must be read, tested and changed by somebody.

## 3. Make it work

[step1_works.py](step1_works.py) has everything in the route:

```bash
uv run python -m lessons.lesson_81_layers.step1_works
```

```text
201 {'lent': 'Dune'}
201 {'lent': 'Emma'}
409 {'detail': 'too many loans'}
```

Fifteen lines, from top to bottom, all in one place. **As long as only this route lends books, this is the best solution.**

## 4. Make it break

[step2_breaks.py](step2_breaks.py) is the night job with the copied code:

```bash
uv run python -m lessons.lesson_81_layers.step2_breaks
```

```text
loans of member 7, at most 2 are allowed: 3
```

Nobody made a mistake while typing. The rule simply lives in two places, and only one of them was changed.

## 5. Make it right

[step3_better.py](step3_better.py) puts the rule into **one function**:

```python
def lend_book(db: Session, book_id: int, member_id: int) -> Book:
    mine = select(func.count()).where(Loan.member_id == member_id)
    if db.scalar(mine) >= MOST_LOANS:
        raise CannotLendError("too many loans")
    ...
    db.flush()
    return book
```

That is a service. It needs no class, no folder and no framework. Two things make it one:

1. **It does not know HTTP.** It raises `CannotLendError`, and not `HTTPException(409)`. The route makes a 409 out of it. The night job writes a line.
2. **It does not commit.** The caller decides what belongs together. The night job lends many books in one transaction.

```bash
uv run python -m lessons.lesson_81_layers.step3_better
```

```text
201 {'lent': 'Dune'}
201 {'lent': 'Emma'}
409 {'detail': 'too many loans'}
book 3 for member 7: too many loans
lent at night: 2
```

The rule can now be tested without a web app: call the function, and look.

### And the repository?

It hides the database behind functions such as `get_book(7)`. The usual reasons for it are:

- "Then we can change the database." SQLAlchemy does that already (lesson 36). And it happens very rarely.
- "Then we can test without a database." But tests with a pretend database do not find wrong questions, races or missing keys. Ours found real mistakes because they use a real one.
- "The same difficult question is needed in five places." **This is a good reason.** But often a function in one file is enough.

[too_much.py](too_much.py) shows where it leads if one adds layers "because one does it that way":

```python
manager.get(
    1
)  # calls service.get(1), which calls repository.get(1), which calls db.get(Book, 1)
```

Three classes, 25 lines, and not one decision in them. **A layer that only hands on is not a layer. It is a detour.**

## 6. Make it fast

There is nothing to measure here. A function call costs less than a millionth of a second. The speed that counts in this lesson is **yours**: in how many files must you look to change one rule?

One warning, though. A repository often hides **how many** questions are asked. `for book in books: repository.get_author(book)` looks innocent, and is N+1 (lesson 33).

## 7. Trade-offs

| Way | What it costs | When not to use it |
|---|---|---|
| Everything in the route | The rule cannot be used elsewhere | As soon as a second caller appears |
| A service function | One more place to look | If it would only hand on |
| A repository | Many small functions, and the power of SQLAlchemy is hidden | If each question is needed only once |
| All layers for everything | Each change goes through many files | In small apps. In very large ones with many teams, it can be worth it |

**A simple rule:** take the step to a new layer when you need the same thing for the **second** time, and not before. To move a function later is easy.

## What changed in the Smart Library

Nothing, and that is a decision. Its rules live in the routes and in small functions such as `check_fair_share` in [app/loans.py](../../app/loans.py). Only one place lends books. Its errors are already free of HTTP exceptions: `raise NoCopyLeftError`, and one place makes answers of them (lesson 17). So a second caller could be added in a few minutes.

## Remember

- Each rule lives in exactly one place.
- A service does not know HTTP, and does not commit.
- A layer needs a reason. "One does it that way" is none.
- Wait for the second caller.
- Tests with a real database find more.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [Martin Fowler: Service Layer](https://martinfowler.com/eaaCatalog/serviceLayer.html) and [Repository](https://martinfowler.com/eaaCatalog/repository.html)
- `reference/sqlalchemy/doc/build/orm/session_basics.rst`, about who should commit
- [test_lesson.py](test_lesson.py) checks the claims.
