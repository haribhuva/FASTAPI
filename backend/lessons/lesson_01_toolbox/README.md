# Lesson 1: Your toolbox

After this lesson you can run a project and find the cause of an error.

You do not need to understand every line of Python yet. Lesson 3 teaches that. Today
you learn where code runs, and how to read what it tells you when it fails.

Type every command in the terminal, from the `backend` folder. The
[setup guide](../../docs/SETUP.md) shows how to open it.

## 1. The problem

A librarian writes a small program. It works on her computer. She sends it to a
friend, and it crashes at once.

Nothing in the program changed. So what did?

The program was relying on something that only her computer had. And the friend sees
several lines of strange text, panics, and closes the window. The answer was in that
text.

This lesson solves both problems: **making a program run the same way everywhere**, and
**reading the message when it fails**. The message helps even when the setup is fine and
the data is wrong.

## 2. First principles

**Python** is a language for giving a computer instructions. It is also the name of
the program that reads those instructions and carries them out. A file of Python
instructions ends in `.py`.

Nobody writes everything from zero. A **package** is code that other people wrote and
shared. **FastAPI** is a package that helps us build the library's front desk.

Packages use other packages. A package that yours needs is called a **dependency**.

Packages also change over time, so each new edition gets a **version** number, such as
`0.168.4`. Different versions can behave differently.

Now the important step. Suppose two projects on one computer need different versions of
the same package. If they share one set of packages, one project loses.

So each project gets its own private set. That is a **virtual environment**. Ours is the
`.venv` folder.

**uv** is the tool that looks after all this:

```mermaid
flowchart LR
    A["pyproject.toml<br/>what we ask for"] --> B["uv"]
    B --> C["uv.lock<br/>exact versions chosen"]
    C --> D[".venv<br/>the installed packages"]
    D --> E["uv run<br/>runs our program with them"]
```

- `pyproject.toml` is a short list of the packages **we ask for**.
- `uv.lock` is the full list of **exact versions** uv chose, including dependencies of
  dependencies.

**In the library:** each project is a reading room with its own shelf. One room can hold
the 2020 edition of a book, and another room the 2026 edition.

**Where this picture stops being accurate:** a virtual environment separates packages
only. It is not a locked room. A program inside it can still read and delete your other
files.

## 3. Make it work

Run this:

```bash
uv run python lessons/lesson_01_toolbox/step1_works.py
```

You should see something like this. Your folder path may differ:

```text
Welcome to the Smart Library
Python used: /home/dev-243/Desktop/Repos/FASTAPI/backend/.venv/bin/python
FastAPI version: 0.168.4
```

The important lines of [step1_works.py](step1_works.py):

| Line | Why it is there |
|---|---|
| `import sys` | Loads a tool that comes with Python. It knows which Python is running. |
| `import fastapi` | Loads the FastAPI package. This fails if the package is missing. |
| `print(...)` | Shows text in the terminal. |

Look at the second line of the output. The path contains `.venv`. That is your proof
that the program used this project's own packages.

## 4. Make it break

The next three commands are **meant to fail**. You have not broken anything.

### Failure 1: the wrong Python

Now run the same file without uv. This uses the computer's general Python.
(This path is for Linux. Other systems keep Python elsewhere.)

```bash
/usr/bin/python3 lessons/lesson_01_toolbox/step1_works.py
```

```text
Traceback (most recent call last):
  File "/home/dev-243/Desktop/Repos/FASTAPI/backend/lessons/lesson_01_toolbox/step1_works.py", line 5, in <module>
    import fastapi
ModuleNotFoundError: No module named 'fastapi'
```

For now, read only the last line. We decode the rest in Failure 3.

The file is the same, but the result is different. The general Python does not have
FastAPI. This is what happened to the librarian's friend.

### Failure 2: versions that cannot live together

FastAPI needs a package called Starlette. This command asks uv for our FastAPI together
with an old Starlette. It only asks. It does not install anything in our project.

`==` means "exactly this version", and `>=` means "this version or newer". You do not need
to learn the rest of this command, so just copy it. It needs the internet:

```bash
printf 'fastapi==0.168.4\nstarlette==0.40.0\n' | uv pip compile -
```

```text
error: No solution found when resolving dependencies
  cause: Because fastapi>=0.168.4 depends on starlette>=1.6.0 and you require fastapi==0.168.4, we can conclude that you require starlette>=1.6.0.
         And because you require starlette==0.40.0, we can conclude that your requirements are unsatisfiable.
```

In plain words: "This FastAPI needs Starlette 1.6.0 or newer. You asked for 0.40.0. Both
cannot be true."

uv refuses **before** changing anything. That is much better than a crash later.

### Failure 3: bad data

A **bug** is a mistake in a program. [step2_breaks.py](step2_breaks.py) has one on
purpose. It adds up the pages of three books, but somebody typed one number as words:

```bash
uv run python lessons/lesson_01_toolbox/step2_breaks.py
```

```text
Counting pages...
Traceback (most recent call last):
  File "/home/dev-243/Desktop/Repos/FASTAPI/backend/lessons/lesson_01_toolbox/step2_breaks.py", line 15, in <module>
    print("Total pages:", count_pages(typed_by_staff))
                          ~~~~~~~~~~~^^^^^^^^^^^^^^^^
  File "/home/dev-243/Desktop/Repos/FASTAPI/backend/lessons/lesson_01_toolbox/step2_breaks.py", line 7, in count_pages
    total = total + int(pages)
                    ~~~^^^^^^^
ValueError: invalid literal for int() with base 10: 'three hundred'
```

This block is a **traceback**. It is the trail of steps that led to the crash. "Most recent
call last" means the newest step is at the bottom.

**Read it from the bottom up:**

1. **Last line: what went wrong.** `ValueError` is the kind of error. `int()` is
   Python's tool for turning text into a whole number. It could not do that with
   `'three hundred'`. ("Base 10" just means ordinary counting numbers.)
2. **The lines just above: where it happened.** The file is `step2_breaks.py`, line 7.
   The `~~~^^^` marks point at the exact spot. `count_pages` is the part of the program that
   was running.
3. **Higher up: how we got there.** Line 15 started the work that reached line 7.
   `<module>` means the main part of the file.

Open the file and find line 7, using the numbers on the left. That is where it **crashed**.
Now look at line 12. That is where the bad value was typed, and it is the **cause**. The
traceback never mentions line 12. The place that crashes and the cause are often different.

## 5. Make it right

**The wrong Python:** start commands with `uv run`. It uses the project's own packages.

**Clashing versions:** give each project its own environment. Here is the proof. The first
command makes a temporary environment with an older FastAPI, so it needs the internet. The
second uses ours. Copy them; you do not need to memorise them:

```bash
uv run --no-project --isolated --with "fastapi==0.115.0" python -c "import fastapi; print('temporary environment:', fastapi.__version__)"
uv run python -c "import fastapi; print('our project:', fastapi.__version__)"
```

```text
temporary environment: 0.115.0
our project: 0.168.4
```

The first command may also print lines about downloading. Both versions exist on one
computer, and neither disturbs the other.

**Bad data:** [step3_better.py](step3_better.py) tells staff which book to correct:

```bash
uv run python lessons/lesson_01_toolbox/step3_better.py
```

```text
Counting pages...
Please correct the list. Book 3: 'three hundred' is not a whole number of pages
```

What changed from step 2:

| New part | Why it is there |
|---|---|
| `try:` | "Try this. It might fail." |
| `except ValueError` | "If it fails in this way, do the following." |
| `message = ...` | Names the book and the bad value, in words that staff understand |

Lesson 3 teaches how to write these yourself.

Why not just skip the bad book? The others have 310 and 288 pages, so the program would
print 598. That total looks fine,
but it is wrong. **A clear failure is safer than a quiet wrong answer.**

## 6. Make it fast

We skip this step. This lesson is about running programs correctly, and it has no useful
speed comparison.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| One environment per project | Some disk space | A tiny script that uses no packages does not need one |
| Exact versions | You must update them yourself, including security fixes | A package made for others to install usually accepts a range, such as "version 2 or newer" |
| Stopping on bad data | Someone must correct the data before work continues | A task where a missing item is harmless, if you report it clearly |

## What changed in the Smart Library

Nothing in `app/` yet. You now have the tools to run it once we build it. The first working
part of the front desk arrives in lesson 8.

## Remember

- `uv run` uses this project's own packages.
- `pyproject.toml` is what we ask for. `uv.lock` is exactly what we got.
- Read a traceback from the bottom up.
- The line that crashes is not always the cause.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/fastapi/docs/en/docs/virtual-environments.md`
- `pyproject.toml` and `uv.lock` in this project
- FastAPI's Starlette requirement: `Requires-Dist` in the installed FastAPI 0.168.4
- All output above came from running the commands on Python 3.14.4 with uv 0.13.9.
  [test_lesson.py](test_lesson.py) checks the three programs. The two version commands in
  sections 4 and 5 need the internet, so they were run by hand.
