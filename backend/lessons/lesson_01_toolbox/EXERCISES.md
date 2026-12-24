# Lesson 1: Exercises

Try each one before opening [SOLUTIONS.md](SOLUTIONS.md). Run every command from the
`backend` folder.

## Easy: read the package list

This command lists the packages that FastAPI itself asks for:

```bash
uv tree --package fastapi --depth 1
```

1. Which version of Starlette do we have?
2. You never asked for Starlette. Why is it here?

## Medium: be the detective

A friend sends you this message. Do not run anything.

```text
Traceback (most recent call last):
  File "report.py", line 12, in <module>
    print(average_pages(1240, 0))
          ~~~~~~~~~~~~~^^^^^^^^^
  File "report.py", line 4, in average_pages
    return total_pages / number_of_books
           ~~~~~~~~~~~~^~~~~~~~~~~~~~~~~
ZeroDivisionError: division by zero
```

1. What went wrong?
2. On which line did it crash?
3. Which line passed in the value that caused it?
4. What would you ask your friend?

## Hard: the quiet wrong answer

1. In VS Code's file list, right-click `step3_better.py` and choose **Copy**. Right-click
   the `lesson_01_toolbox` folder and choose **Paste**. Rename the new file `my_pages.py`.
2. In `my_pages.py`, change `"288"` to `"-288"`, **and** change `"three hundred"` to
   `"300"`. Save with Ctrl+S.
3. Run it:

   ```bash
   uv run python lessons/lesson_01_toolbox/my_pages.py
   ```

4. What does it print? Why is this worse than a crash?
5. In plain words, not code: what extra check does the program need?

You can delete `my_pages.py` when you finish.

## Quiz

1. What is a dependency?
2. What is the difference between `pyproject.toml` and `uv.lock`?
3. You see `No module named 'fastapi'`, but the project works for a teammate. What do you
   check first?
4. Why do we read a traceback from the bottom?
5. Does a virtual environment protect your files from a harmful package?
