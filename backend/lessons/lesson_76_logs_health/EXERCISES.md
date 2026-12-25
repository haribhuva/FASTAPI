# Lesson 76: Exercises

## Easy: live or ready?

For each trouble, say what `live` and `ready` should answer:

1. The database is being restarted.
2. All helper threads of the app hang for ever.
3. Redis is gone.
4. The app has just started, and is still reading a large file.

## Medium: questions to a log

In `my_search.py`, write a function `slowest(lines: list[str], number: int = 3) -> list[str]`. It gets log lines in JSON, and returns the request numbers of the slowest visits, the slowest first.

Lines without `ms`, and lines that are not JSON, are skipped. A log is never perfectly clean.

Test it with the lines from `step3_better.py`, and two dirty ones.

## Hard: one failure is no failure

A single missed answer may be a hiccup. In `my_guard.py`, write a class `CalmGuard(Guard)`. It starts a copy again only if `alive` said "no" **three times in a row**.

Test: two failures and then a success change nothing. The third failure in a row starts the copy again, and then the counting begins anew.

## Quiz

1. Why is a log for programs written with fields?
2. What happens if `live` asks the database?
3. Why may `live` simply return "alive", without checking anything?
4. Why does our "ready" not ask Redis?
5. Why does a health check not tell the reason for its "no" to everybody?
