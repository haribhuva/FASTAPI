# Lesson 60: Exercises

## Easy: computer or internet?

Which of these may be on the internet? For the others, what can happen?

1. `debug=True`
2. `allowed_hosts=["library.example"]`
3. The database password `choose-a-long-password`, from a public example file
4. An error page that says only: "Something went wrong. Number 8f3a."

## Medium: one more rule

Add a new setting: how many days a backup is kept.

In `my_rule.py`, make a class `MySettings(Settings)` with `backup_days: int = 0`. Write `my_problems(settings) -> list[str]`. It returns all problems from `problems`, and also `"backup_days must be at least 7"` if that is not so. On your own computer (`local`), there are no problems.

Test the borders: 6, 7, and `local` with 0.

```bash
uv run pytest lessons/lesson_60_misconfiguration/test_my_rule.py
```

## Hard: look from the outside

Settings can be right, and still have no effect. In `my_look.py`, write `look(client: TestClient) -> list[str]`. It asks a running app only from the **outside**, and returns what it finds:

- `"/docs is open"`
- `"no nosniff header"`, if the answer to `/` lacks `X-Content-Type-Options: nosniff`
- `"a missing page shows code"`, if the answer to `/nothing-here` contains `.py`

Test it with our real app (`from app.main import app`), and with an empty `FastAPI()`. What does it find in each? Which holes can such a look from the outside never find?

## Quiz

1. Why is a long error page dangerous?
2. Why does the app refuse to start, instead of writing a warning?
3. Why does the text of the error not contain the password?
4. Why is hiding `/docs` not enough protection?
5. Which value should a setting have if nobody sets it?
