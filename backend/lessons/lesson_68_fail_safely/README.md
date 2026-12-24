# Lesson 68: A10 Mishandling of Exceptional Conditions

After this lesson your app stays safe when something goes wrong.

> Demonstrate this only against your own local app.

## 1. The problem

On a normal day, everything is right. Eve may not enter the archive, and Asha pays her fine of 4.

Then the bad day comes. The service that knows the librarians does not answer. The printer for receipts has no paper. Suddenly, **Eve is in the archive**, and Asha has paid **twice**.

Nobody attacked anything. But an attacker likes bad days, and can sometimes **make** one.

## 2. First principles

Each program has two halves: what happens when all goes well, and what happens when it does not. The second half is rarely tried. It is new in the OWASP list of 2025.

Three questions for each `except`:

1. **Is the door open or closed now?** If we cannot check something, the answer must be "no". This is called **fail closed**. The opposite is *fail open*.
2. **Is something half done?** All or nothing (lesson 30).
3. **What do we tell the visitor?** Little. And ourselves? Everything.

**In the library:** the electric lock of the archive has no power. A good lock stays closed. A bad one opens. For the emergency exit, it is the other way round: people must get **out**. So "safe" depends on what you protect.

**Where this picture stops being accurate:** in a building, you hear when the power goes. A program with `except: pass` hides it from everybody.

## 3. Make it work

```bash
uv run python -m lessons.lesson_68_fail_safely.step1_works
```

```text
Eve:   403
Libby: the first edition of 1605
Asha:  paid (6, 0)
```

The two numbers are Asha's money, and what she must still pay.

## 4. Make it break

Look at these lines in [step1_works.py](step1_works.py). They look friendly:

```python
try:
    allowed = app.state.door.may_enter(name)
except Exception:
    allowed = True  # "Do not annoy people because of a small problem."
```

```python
asha.balance -= asha.fine
session.commit()
app.state.printer.print_receipt(asha.name)
asha.fine = 0
session.commit()
```

[step2_breaks.py](step2_breaks.py) switches off the service, and takes away the paper:

```bash
uv run python -m lessons.lesson_68_fail_safely.step2_breaks
```

```text
Eve:   the first edition of 1605
Asha:  Error: no paper in /dev/usb/lp0 (6, 4)
Asha:  Error: no paper in /dev/usb/lp0 (2, 4)
```

- **Open on doubt.** Whoever can stop the service, for example with very many requests, opens the archive.
- **Half done.** The money is gone, but the fine is still there. Asha sees an error, tries again, and pays again.
- **Too many words.** The visitor reads the names of our devices.

```bash
TRY=step1_works uv run pytest lessons/lesson_68_fail_safely
```

```text
4 failed, 1 passed
```

Only the test for the good day is green.

## 5. Make it right

From [step3_better.py](step3_better.py).

**Closed on doubt:**

```python
except ConnectionError as error:
    logger.warning("the door service does not answer")
    raise HTTPException(503, "Please try again later") from error
```

We catch only the error that we expect, and not `Exception`. 503 means "not now". It is not a 403, because we do not know whether this person may enter.

**All or nothing:**

```python
asha.balance -= asha.fine
asha.fine = 0
session.commit()  # one commit: both changes, or none
```

First everything that belongs together, with **one** commit. Then the things that cannot be taken back or repeated, such as printing or sending a mail. Is the receipt important for the payment? No. So here, we continue, and say honestly what is missing.

**One net under everything:**

```python
def answer_surprise(request: Request, error: Exception) -> JSONResponse:
    number = uuid.uuid4().hex[:8]
    logger.error("surprise %s", number, exc_info=error)
    return JSONResponse(
        {"detail": "Something went wrong on our side", "number": number}, 500
    )
```

The visitor gets a number, and we find everything under this number (lessons 17 and 50). This net is for what we did **not** think of. It does not replace the other two.

```bash
uv run python -m lessons.lesson_68_fail_safely.step3_better
```

```text
Eve:   {'detail': 'Please try again later'}
Libby: {'detail': 'Please try again later'}
Asha:  paid, but we could not print the receipt (6, 0)
Asha:  paid, but we could not print the receipt (6, 0)
```

(Between them, you also see the warnings from our own log.) The second try costs nothing, because the fine is 0. Yes, Libby has to wait too. That is the price.

### Continue, or stop?

| What fails? | What do we do? |
|---|---|
| The check whether somebody **may** do something | Stop |
| A step that belongs to the others | Stop, and take everything back |
| Something extra: a receipt, a recommendation, a picture | Continue, and write it into the log |

## 6. Make it fast

An error that is noticed at once is also quicker. But a service that does not answer can hold us for a long time. So each call to another program needs a time limit (lesson 13). Our database has one since lesson 46. Lessons 74 and 75 are about services that fail often.

## 7. Trade-offs

- **Fail closed** protects the archive, but if the service is out of order, nobody can work. For an important service, think of a second one, or a short memory of the last answers.
- **Catch a lot**, and the app never crashes, but it hides mistakes. **Catch little**, and you see them. Catch only what you can really **do** something about.

## What changed in the Smart Library

The app itself did not need a change. We went through each `except` in `app/`, with the three questions:

- A session is always closed, and what has no commit is taken back (`get_session`).
- If the pool is full or a lock takes too long, the answer is 503, and never "allowed".
- Surprises get a number. The text of the error stays in our log.

New is a test in [app/test_loans.py](../../app/test_loans.py): the program fails in the middle of lending, **after** it has taken the copy. Afterwards, the copy is on the shelf again.

## Checklist

- [ ] If a check fails, the answer is no.
- [ ] No `except: pass`, and no `except Exception` without a good reason.
- [ ] What belongs together is in one transaction.
- [ ] Visitors see a number, and no names of files, tables or computers.
- [ ] There are tests for the bad day: the service is away, the disk is full, it crashes in the middle.

## Remember

- If you cannot check it, the answer is no.
- One commit for what belongs together. After that, the mail and the printer.
- Few words for the visitor, all of them for our log.
- Test the bad day.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [OWASP Top 10:2025, A10 Mishandling of Exceptional Conditions](https://owasp.org/Top10/2025/A10_2025-Mishandling_of_Exceptional_Conditions/)
- `reference/fastapi/docs/en/docs/tutorial/handling-errors.md`
- [test_lesson.py](test_lesson.py) checks the claims.
