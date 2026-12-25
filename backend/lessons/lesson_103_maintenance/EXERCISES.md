# Lesson 103: Exercises

## Easy: is this a backup?

1. A second database that follows the first one at once.
2. A file from last night, on the same disk as the database.
3. A file from last night in another city. Nobody has ever tried to load it.
4. The code of the app on GitHub.

## Medium: which ones may go?

We keep 14 days. That is not enough if somebody notices an accident only after six weeks. In `my_rotation.py`, write `keep(days: list[date], today: date) -> set[date]`. It gets the days of all backups, and returns those that stay:

- all of the last 14 days (today counts as the first one),
- and also the **first** one of each month, for the last 12 months (this month counts as the first one).

What does your function return if all backups are old, because the script has been broken for a year? Is that good?

## Hard: is the newest backup well?

A script that does not run at all does not report an error. In `my_guard.py`, write `problem(folder: Path, now: datetime) -> str | None`. It looks at the files `library-*.dump` and returns a sentence, or `None` if all is well:

- there is no backup,
- the newest one is older than 26 hours (why not 24?),
- it is much smaller than the one before, less than half,
- the time in the name lies in the future.

The names look like `library-2026-05-04T03-15-00.dump`. The time in them is UTC.

## Quiz

1. What was the worst thing about the careless script?
2. Why does `restore.sh` never write into the real database?
3. What do you lose if you load the backup of last night at 5 in the afternoon?
4. Why do you update one package at a time?
5. How do you know that a backup really works?
