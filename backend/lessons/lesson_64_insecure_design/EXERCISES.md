# Lesson 64: Exercises

## Easy: code or plan?

Is the code wrong, or the plan?

1. A voucher for new members works again after somebody deletes their account and joins again.
2. `if stars > 5` should have been `if stars >= 5`.
3. Everybody may write reviews, also for books that they never borrowed.
4. The limit is 5 books, but because of a missing lock, somebody got 7.

## Medium: books that never come back

A member may extend a loan by 28 days. Eve extends the exam book every month, for a whole year.

First fill in one line of the table: what can go wrong, what do we do, which test? Then write it in `my_extend.py`:

- a table `MyLoan` with `id`, `due_on` (a date), and `extensions` (a number that begins with 0)
- `extend(session, loan_id) -> None`: adds 28 days, at most **twice**. After that, `RefusedError`.

Look, count and change in **one** `UPDATE`. Then no lock is needed. Hint: `values(due_on=...)` cannot easily add days in the same way in all databases. So read the date first, and put `extensions` into the `where`.

```bash
uv run pytest lessons/lesson_64_insecure_design/test_my_extend.py
```

## Hard: a code by telephone

Members who forgot their password get a code with 6 digits by SMS. A colleague has built it: the code is right, or it is not.

1. Write the threat model as a table with at least four lines. Think of guessing, of time, of using a code twice, and of the costs of SMS.
2. In `my_code.py`, write a class `Codes`. `send(member_id, now) -> str` makes a new code (with `secrets`), and an old one ends. `check(member_id, code, now) -> bool` allows at most 5 tries for each code, for 10 minutes, and each code works once. `send` allows at most 3 codes in an hour for each member, and otherwise raises `RefusedError`. `now` is a number of seconds.
3. How likely is it that an attacker guesses right, with all codes of one hour?

## Quiz

1. Why do normal tests not find a wrong plan?
2. What are the four questions of threat modelling?
3. Why is a limit for requests not enough against Eve?
4. Why do we lock the member, and not the loans?
5. Why should you write down a danger that you do not solve?
