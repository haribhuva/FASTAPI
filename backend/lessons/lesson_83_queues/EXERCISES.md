# Lesson 83: Exercises

## Easy: queue or not?

Where would you do it: during the visit, as a background task, or as a job?

1. Check whether a copy of the book is on the shelf.
2. Send a bill.
3. Count that somebody has looked at a page.
4. Read in 50,000 books from a file.
5. Send the letter "your password was changed".

## Medium: how long does the queue make people wait?

In `my_watch.py`, write a function `look(db: Session, now: datetime) -> dict[str, float]` with three values:

- `waiting`: how many jobs may run now (`run_at <= now`, and still have tries left)
- `oldest`: how many seconds the oldest of them has been waiting since its `run_at`, or 0
- `given_up`: how many have no tries left, and are not borrowed any more

Test it with `practice_jobs` from `library.py`.

## Hard: no reminder twice

Every morning, each member with a loan that ends tomorrow should get a reminder. Three copies of the app start this at the same time (see the hard exercise of lesson 82).

In `my_reminders.py`:

1. Make an own table `reminders` with `loan_id` and `day`. **Both together** are the primary key.
2. Write `remind(db: Session, loan_ids: list[int], day: date) -> int`. For each loan, it adds a row and a job in **one** transaction. If the row is already there, it adds no job. It returns the number of new jobs. Use `insert(...).on_conflict_do_nothing().returning(...)`, with `insert` from `sqlalchemy.dialects.postgresql`. It returns nothing if the row was already there.
3. Let 3 threads call it for the same 20 loans. How many jobs are there?

## Quiz

1. Which three questions does a good queue answer?
2. What does `SKIP LOCKED` do?
3. Why do we save the loan and the job in one transaction?
4. Why can a letter still go out twice?
5. What do you lose if you move the members into a service of their own?
