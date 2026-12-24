# Lesson 23: Exercises

## Easy: may it be lost?

For each job, choose: before the answer, a background task, or a queue.

1. Check whether the book is still free
2. Send the receipt for a payment
3. Count how often a page was visited
4. Make a report of a whole year, which takes ten minutes
5. Delete a temporary file

## Medium: a diary in the background

In `my_diary.py` in this folder, write `POST /visits/{name}`. It answers at once with `{"message": "Hello, Asha"}`. A background task then adds the line `Asha was here` to the file
`practice/diary.txt`.

- `Path("practice").mkdir(exist_ok=True)` makes the folder if it is missing.
- Start with `path = Path("practice/diary.txt")`. This `Path` comes from `pathlib`. It is not FastAPI's `Path`.
- `with path.open("a") as file:` opens a file to **add** something at its end, and `file.write("text\n")` writes it.

Then answer: is a background task good enough for this? What if the diary were used to write bills?

## Hard: the letter that came twice

Use `JobQueue` from [step3_better.py](step3_better.py). In `test_my_queue.py`, show that a job can be done twice. Your test plays a worker that sends the letter and **then** crashes:

- Make a list `sent`. The job function receives the whole job, and the name is `job["name"]`. It adds the name to the list, and then raises `KeyboardInterrupt`. `except Exception` does not catch that one, just as it cannot catch a real crash.
- Use `pytest.raises(KeyboardInterrupt)` around the first `work_once`.
- Then make a new `JobQueue` for the same folder, call `bring_back_unfinished()`, and work once more, with a job function that does not crash.

pytest can give your test an empty folder of its own: name a parameter `tmp_path`, with the type hint `Path`.

```bash
uv run pytest lessons/lesson_23_background/test_my_queue.py
```

How often is the name in `sent`? Write one idea for making this harmless.

## Quiz

1. Where does a background task keep its note?
2. What is the difference between a polite stop and a crash?
3. Why do we answer 202, and not 201?
4. Why does a job stay in `working` while the worker does it? Why not delete it at once?
5. Why should a queue stop trying after some failures?
