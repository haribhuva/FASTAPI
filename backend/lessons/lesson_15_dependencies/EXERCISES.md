# Lesson 15: Exercises

## Easy: find the dependencies

For each function, write what it needs before it can start. Which of these needs do several functions share?

1. Borrow a book
2. Show a member's name
3. Give a book back
4. Show the opening hours

## Medium: share a shelf

In `my_shelves.py` in this folder, start with:

```python
SHELVES = {"poetry": ["Kim"], "novels": ["Dune", "Emma"]}
```

Write a dependency `get_shelf(shelf_name: str) -> list[str]` that finds a shelf or answers 404. Use it in two functions:

- `GET /shelves/{shelf_name}` shows the titles.
- `GET /shelves/{shelf_name}/count` shows how many there are, as `{"count": 2}`.

Write `raise HTTPException` only **once** in the file.

## Hard: only at night

The library sends reminders only when the hour is before 6. In `my_night.py`, write an app with:

- `get_hour() -> int`, which gives the present hour. `datetime.now().hour` does that, with
  `from datetime import datetime`. The package and the tool inside it have the same name. `.hour` is a value, so it has no brackets.
- `check_night`, which needs the hour, and answers 409 from 6 o'clock on.
- `POST /reminders`, which uses `check_night` in its decorator.

In `test_my_night.py`, test the hours 5 and 6. Both tests must pass at any time of the day.

Then answer: why should you test 5 and 6, and not 3 and 15?

## Quiz

1. What is dependency injection, in one sentence?
2. Why do we write `Depends(get_book)` and not `Depends(get_book())`?
3. Two parts of one request need the same dependency. How often does it run?
4. When do you put a dependency in the decorator, and not in a parameter?
5. Why must a test clear `app.dependency_overrides`?
