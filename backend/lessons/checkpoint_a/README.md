# Checkpoint A: who is late?

You have finished lessons 1 to 7. First answer the review quiz in the
[roadmap](../../ROADMAP.md). Then build this small program yourself.

There is no solution in this folder, on purpose. Try first. Then ask for a review of your work.

## The task

[loans.json](loans.json) holds three loans. Write a program that shows which books are late.

In `overdue.py`, in this folder, write a function called `overdue_loans(text, today)`:

- `text` is JSON text that holds a list of loans.
- `today` is a date written as text, such as `"2026-12-24"`.
- It **returns** a list of the loans that are late.
- If the text is not valid JSON, it raises a `ValueError` with a clear message.

Then read the file, and print one clear line for each late loan. For `"2026-12-24"`, Asha and
Meera are late, and Ravi is not.

## Things you need

- Dates written as year-month-day can be compared with `<`, even as text. So
  `"2026-12-01" < "2026-12-24"` is true.
- This reads a whole file into text:

  ```python
  from pathlib import Path

  text = Path("lessons/checkpoint_a/loans.json").read_text()
  ```

- Put the reading and printing under `if __name__ == "__main__":`.
- When you catch one exception and raise a clearer one, write `raise ... from error`, where
  `error` is the name you gave to the first one.

## The tests

In `test_overdue.py`, write at least three tests. Give the function text directly, so that you do
not need a file. Test at least:

1. a loan that is late
2. a loan that is due **today** (first decide: is that late?)
3. text that is not JSON

Run them from `backend`:

```bash
uv run pytest lessons/checkpoint_a
```

## You are done when

- [ ] the program prints Asha and Meera
- [ ] all your tests pass
- [ ] at least one test fails when you damage the rule on purpose
- [ ] you can explain every line to a friend
