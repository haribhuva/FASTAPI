# Lesson 17: Exercises

## Easy: where is the problem?

For each problem, choose a status that starts with 4 or with 5, and write one short sentence for the visitor.

1. The visitor asks for a member who does not exist.
2. The disk of our computer is full.
3. The visitor wants to borrow an eleventh book, but ten is the limit.
4. Our code divides by zero.

## Medium: the limit of ten books

Copy [step3_better.py](step3_better.py) to `my_errors.py`, in the same folder. Add a new member of the family, `TooManyBooksError`:

- status 409
- code `too_many_books`
- a helpful sentence

Raise it in `save_loan` when `book_id` is 3. (Add book 3 to `BOOKS` first.) How many handlers did you have to change?

## Hard: prove that nothing leaks

In `test_my_errors.py`, write two tests for your file:

1. Borrowing book 1 gives a 500, and the text of the answer (`response.text`) does not contain `password`.
2. Joining with a name, and a password that is too short, gives a 422, and the text does not contain that password.

As in lesson 16, make the client with `TestClient(app, raise_server_exceptions=False)`.

Then delete the handler for `RequestValidationError`: the decorator and its whole function. Which test fails, and why?

## Quiz

1. Why do we give both a `code` and a `detail`?
2. Why is an error with status 200 a problem?
3. What is wrong with `except Exception` around a whole function?
4. A visitor reports the number `02e2c5d2`. What do you do?
5. When should a function catch an error itself?
