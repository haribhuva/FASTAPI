# Lesson 12: Exercises

Never use a real password in an exercise.

## Easy: where does it belong?

For each value, choose: **code**, **setting**, or **secret setting**.

1. The password of the database
2. The number of days in a week
3. The address of the mail service
4. The key for a paid AI service
5. The highest number of books one request may ask for

## Medium: settings for late fees

In `my_settings.py` in this folder, write a `Settings` class with the prefix `FEES_` and these fields:

- `fee_per_day`: a whole number from 1 to 100, normally 5
- `currency`: only `"EUR"` or `"INR"`, normally `"EUR"`
- `bank_key`: a secret with at least 20 characters, and no default

Copy the import lines from [step3_better.py](step3_better.py). Do not read a `.env` file here. Errors must not show the values
that were given.

Print the settings under `if __name__ == "__main__":`. The tests of the next exercise import this file, and must not run that
part. Run it from `backend` three times: without a key,
with a good key, and with a fee of `0`. Remember that the name before each command starts with `FEES_`.

## Hard: a test that does not depend on your computer

A test must not use the settings that happen to be on your computer. pytest has a tool for this, called `monkeypatch`. Name it
as a parameter of your test, and pytest hands it over. It changes environment variables, and puts them back after the test:

```python
monkeypatch.setenv("FEES_CURRENCY", "INR")  # set one
monkeypatch.delenv("FEES_CURRENCY", raising=False)  # remove it, if it is there
```

In `test_my_settings.py`, write three tests:

1. With only a good key, the fee is 5.
2. Without a key, `Settings()` raises a `ValidationError`. Use `pytest.raises`, as in lesson 3, and import the error from
   `pydantic`.
3. A key that is too short does not appear in the error's text. Write `with pytest.raises(ValidationError) as caught:`. After
   the block, `str(caught.value)` is the text of the error.

Start with these lines, and give the parameter the type hint `pytest.MonkeyPatch`:

```python
import pytest
from pydantic import ValidationError

from lessons.lesson_12_settings.my_settings import Settings
```

```bash
uv run pytest lessons/lesson_12_settings/test_my_settings.py
```

## Quiz

1. Why is `if DEBUG:` wrong when `DEBUG` came from `os.environ`?
2. Which file goes into Git, `.env` or `.env.example`? Why?
3. You set `LIBRARY_MAX_BOKS_PER_PAGE=20` in the terminal, and nothing changes. Why is there no error?
4. You changed `.env`, but the app still uses the old value. What must you do?
5. You committed a real key, and removed it in the next commit. Are you safe?
