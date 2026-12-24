# Lesson 38: Exercises

## Easy: which letter?

Which letter of ACID is this about?

1. The power fails one second after the commit. The loan is still there.
2. A loan with a member who does not exist is refused.
3. A crash comes between "one copy less" and "new loan". Neither of them happened.
4. While you save ten books, a visitor sees none of them, and then all ten.

## Medium: a true report

In `my_report.py` in this folder, write `my_report(engine) -> dict[str, int]`. It asks two questions, and returns the number of titles and the number of all copies, such as `{"titles": 2, "copies": 5}`. Both must belong to the same moment.

In `test_my_report.py`, prove it. You need a way to change something **between** the two questions. Give your function a second parameter, `between: Callable[[], None] = lambda: None`, and call `between()` in the middle. In the test, hand over a function that adds a third book with its own Session. Use the fixture `postgres`, and `fill` from [library.py](library.py).

```bash
uv run pytest lessons/lesson_38_isolation/test_my_report.py
```

## Hard: at most five copies on loan

A member may borrow at most 5 copies. The program counts the loans of the member, and then adds a new row.

1. Make a model `Loan` with `id` and `member_id`, on a `Base` of your own.
2. Write `borrow(session, member_id) -> bool`. It returns `False` if there are 5 loans already.
3. Write a test: the member has 4 loans, and two Sessions call `borrow` before either of them commits. Show that the member ends with 6 loans on the default level.
4. Write a second test with `SERIALIZABLE`: one commit fails. If the same job then runs with `run_safely`, it returns `False`, and the member has 5 loans.

Why would `REPEATABLE READ` not help here?

## Quiz

1. What can be different between two questions in one transaction on the default level?
2. What does `REPEATABLE READ` show you?
3. Asha and Ravi changed **different** rows. Why was the result wrong anyway?
4. Why must you repeat the whole job, and not only the last command?
5. Why is the waiting time between the tries random?
