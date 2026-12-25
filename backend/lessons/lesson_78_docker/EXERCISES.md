# Lesson 78: Exercises

## Easy: what runs again?

In our `Dockerfile`, which lines of the **second** box run again after a change in:

1. `migrations/versions/0005_new.py`?
2. `app/main.py`?
3. `README.md`?

First think, and then ask `runs_again` from `step1_works.py`.

## Medium: a stricter inspector

In `my_inspector.py`, write a function `more_problems(dockerfile: Path) -> list[str]`. It finds:

- `ADD` with an address from the internet. (Nobody checks what comes from there.)
- `EXPOSE` with a door for a database: 5432 or 6379.
- `COPY . .` or `COPY . ./`

Test it with `tmp_path`: write a small wrong recipe, and a right one.

## Hard: how many boxes?

You have a server with 4 cores and 2,000 MB of free memory. One box of the app needs 150 MB. PostgreSQL allows 100 connections. 10 of them must stay free for migrations and for you. Each box has a pool of 5.

In `my_plan.py`, write a function that says how many boxes are possible at most:

```python
def most_boxes(memory: int, each_box: int, connections: int, reserve: int, pool: int) -> int:
```

1. How many are possible here? What sets the limit?
2. Would you really start so many? Look at the measurements in section 6.

## Quiz

1. Why does `uv.lock` come into the box before the code?
2. You delete a secret in the line after `COPY`. Why is it still there?
3. Why does our recipe have two parts?
4. Why do more workers not help if the app waits for the database?
5. Why is `CMD` a list?
