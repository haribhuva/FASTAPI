# Lesson 61: Exercises

## Easy: does the hash help?

Would the hash in `uv.lock` stop it?

1. Somebody replaces the file of version 1.2.3 in the shop by another one.
2. You type `uv add fastpi`, and such a package exists.
3. Version 1.2.3 has had a hole for years. It was found today.
4. You run `uv lock --upgrade`, and the newest version is evil.

## Medium: what has changed?

Reading the changes of `uv.lock` is hard, because there are so many lines. In `my_changes.py`, write `changes(old: dict[str, str], new: dict[str, str]) -> list[str]`. Both dictionaries have the form `{"fastapi": "0.168.4"}`. Return, sorted:

- `"new: evilpackage 1.0"`
- `"gone: oldpackage"`
- `"fastapi 0.168.3 -> 0.168.4"`

Then use `locked()` from step 1 to make such a dictionary from our real lock file.

```bash
uv run pytest lessons/lesson_61_supply_chain/test_my_changes.py
```

## Hard: who has brought this?

The news say: "Hole in `cffi`". We never chose it. Who has brought it?

In `my_guests.py`, write `brought_by(name: str) -> set[str]`: which of **our chosen** packages need it, directly or through others? Use `locked()` and `chosen()`. A package in the lock file has a list `"dependencies"` with `{"name": ...}`. Some have `"optional-dependencies"` too, a dictionary of such lists.

Compare your answer with `uv tree --invert --package cffi`.

## Quiz

1. Which rights does the code of a package have in your app?
2. What does a hash prove, and what not?
3. Why must `uv audit` run again, even if nothing has changed?
4. What does `uv sync --locked` do if the lock file does not fit?
5. What is an SBOM?
