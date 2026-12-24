# Lesson 64: A06 Insecure Design

After this lesson you can think like an attacker **before** you write the code.

> All numbers come from real runs with PostgreSQL 16.16, installed directly on a computer, without Docker. The programs of this lesson use SQLite in memory. One test uses PostgreSQL.

## 1. The problem

The exam is on Monday. The library has 40 copies of the one important book. On Friday, all 40 are gone. **Eve** has them. She sells them in front of the door.

You search the code for the mistake. There is none. Eve is logged in, she borrows only for herself, and no copy is lent twice. Every test is green.

## 2. First principles

There are two kinds of mistakes:

- **The code does not do what the plan says.** Tests and reviews find that.
- **The plan is wrong.** The code does exactly what somebody wanted. But nobody asked: "What if one person does this 40 times?"

The second kind is called **insecure design**. No clever code repairs it, because the rule itself is missing.

So we ask before we write. This is called **threat modelling**, and four questions are enough:

1. **What** are we building?
2. What can **go wrong**? Who would like to misuse it, and how?
3. What do we **do** about it?
4. Did we do a good job? (Tests, and looking again later.)

**In the library:** before the opening, the team sits together, and one person plays the thief. "I am a member. What can I do that you will not like?" That is a cheerful afternoon, and cheaper than 40 books.

**Where this picture stops being accurate:** in a building, a thief can carry only so much. A program borrows 40 books in one second, at night, and from another country.

## 3. Make it work

[step1_works.py](step1_works.py) is good code. It takes a copy in one step, as in lesson 39.

```bash
uv run python -m lessons.lesson_64_insecure_design.step1_works
```

```text
Asha has the book. Copies left: 39
```

## 4. Make it break

[step2_breaks.py](step2_breaks.py) uses exactly this function. Eve only calls it often.

```bash
uv run python -m lessons.lesson_64_insecure_design.step2_breaks
```

```text
Eve has 50 books
Asha: no copy left
```

She took the ten novels as well. The tests that describe such a misuse:

```bash
TRY=step1_works uv run pytest lessons/lesson_64_insecure_design
```

```text
3 failed, 1 passed
```

## 5. Make it right

First on paper. We ask for **each step** of lending: who could misuse it?

| What can go wrong? | What do we do? | Test |
|---|---|---|
| One member takes everything | At most 5 books for each member | `test_one_member_cannot_empty_the_shelf` |
| One member takes the same book many times | One copy for each member | `test_nobody_gets_the_same_book_twice` |
| Ten requests at the same moment slip past the limit | Lock the member while counting | `test_the_limit_holds_when_all_requests_come_at_once` |
| Somebody opens 40 accounts, and takes one exam book with each | Not solved in code. A librarian looks at the identity card when the first book is picked up | (none) |

The last line is important too. **Write down what you do not solve**, and who has decided that. Otherwise everybody believes that somebody else takes care of it.

Now the code, from [step3_better.py](step3_better.py):

```python
session.execute(select(Member).where(Member.id == member_id).with_for_update())
mine = select(func.count()).select_from(Loan).where(Loan.member_id == member_id)
if session.scalar(mine) >= MOST_LOANS:
    raise RefusedError("this member has 5 books already")
if session.scalar(mine.where(Loan.book_id == book_id)) > 0:
    raise RefusedError("this member has this book already")
```

```bash
uv run python -m lessons.lesson_64_insecure_design.step3_better
```

```text
Eve has 5 books
Asha has the book
```

Why the lock? Counting and then adding are two steps. Without the lock, ten requests could all count 4, and all add one (lesson 38). We lock the row of the **member**, because the loans that we count may not exist yet. Other members do not wait.

### Three helpful questions

For every new function, ask:

- What if somebody does it **a thousand times**?
- What if somebody does the steps in **another order**, or leaves one out?
- What if somebody **lies** in every field that they send?

## 6. Make it fast

The limit costs two short questions more for each loan. Both use the index on `member_id` (lesson 41), and a member has at most five loans, so there is very little to count. We did not measure it separately.

It is more important **where** we saved time: a rule on paper takes ten minutes. The same rule after the exam needs a repair, an apology, and 40 new books.

## 7. Trade-offs

- A strict limit also hurts honest people: a teacher needs 30 copies for a class. So a limit needs a person who can make an exception, or a setting.
- Not every danger is worth a rule. Ask: how bad is it, and how likely?
- A threat model for everything is too much work. Do it for what is new, and where there is money, personal data, or something scarce.

A limit for requests (lesson 52) does **not** replace a rule like this one. 40 requests in an hour are not many. OWASP's list for APIs has an own entry for it: *Unrestricted Access to Sensitive Business Flows*.

## What changed in the Smart Library

- One member has at most `LIBRARY_MAX_LOANS_PER_MEMBER` books (5), and never two copies of the same one. The answers are 409 with `too_many_loans` or `has_book_already`.
- The rule is `check_fair_share` in [app/loans.py](../../app/loans.py). The row of the member is locked before.
- [app/test_races.py](../../app/test_races.py) proves it with requests at the same moment.

One design question stays open. Joining is free, so Eve can open several accounts. This library needs a person at the desk for that.

## Checklist

- [ ] For each new function, somebody played the attacker, **before** the code.
- [ ] Everything scarce has a limit for each person.
- [ ] Each rule has a misuse test, also for requests at the same moment.
- [ ] What we do not solve is written down.

## Remember

- Perfect code for a wrong plan is still insecure.
- Ask: "What if somebody does this a thousand times?"
- A misuse test describes the attacker, as other tests describe the visitor.
- Counting and adding need a lock.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [OWASP Top 10:2025, A06 Insecure Design](https://owasp.org/Top10/2025/A06_2025-Insecure_Design/)
- [OWASP API Security: Unrestricted Access to Sensitive Business Flows](https://owasp.org/API-Security/editions/2023/en/0xa6-unrestricted-access-to-sensitive-business-flows/)
- [OWASP: Threat Modeling](https://owasp.org/www-community/Threat_Modeling), with the four questions
- [test_lesson.py](test_lesson.py) checks the claims.
