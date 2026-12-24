# Lesson 23: Background tasks and job queues

After this lesson you can decide which work may be lost in a crash, and which work must be written down first.

## 1. The problem

A new member joins, and the library sends a welcome letter by email. The mail service needs three seconds. Must the visitor look at an empty page all that time?

No. We can answer at once, and send the letter afterwards.

But now we have made a **promise**. The visitor has read "a letter is on its way". What if our program stops before it is sent?

## 2. First principles

Some work must be finished before the answer, and some may follow. Ask two questions:

1. **Does the visitor need the result now?** If yes, do it before you answer.
2. **What if it never happens?** If that would be bad, write it down first.

The second question matters, because "later" must be stored **somewhere**:

| Where the note is | After a crash |
|---|---|
| In the memory of the app | It is gone |
| In a file or a database | It is still there |

A **job queue** is a list of written notes. One program writes jobs into it. Another program, the **worker**, takes them out and does them.

```mermaid
flowchart LR
    A["Web app"] -->|writes a job| Q["Queue<br/>on the disk"]
    A -->|answers at once| V["Visitor"]
    Q -->|takes a job| W["Worker"]
    W --> M["Mail service"]
```

**In the library:** a background task is a librarian who says "I will remember that". A queue is a box with written notes on the desk.

**Where this picture stops being accurate:** a librarian who forgot may remember it later. A program that has stopped remembers nothing at all.

## 3. Make it work

FastAPI has a simple tool for "later". From [step1_works.py](step1_works.py):

```python
@app.post("/quick/{name}")
def join(name: str, tasks: BackgroundTasks) -> dict[str, str]:
    tasks.add_task(send_letter, name)
    return {"message": f"Welcome, {name}"}
```

`BackgroundTasks` comes from `fastapi`. You name it as a parameter, and FastAPI hands it over. `add_task(send_letter, name)` means: "after the answer, call `send_letter(name)`". We
hand over the function without brackets, and then its values.

```bash
uv run uvicorn lessons.lesson_23_background.step1_works:app
```

Open http://127.0.0.1:8000/docs, and try `POST /slow/{name}` and `POST /quick/{name}`. The first needs three seconds. The second answers at once, and three seconds later the terminal says
`letter sent to Asha`.

Press Ctrl+C to stop the server. If a letter is still being sent, Uvicorn waits for it:
`Waiting for background tasks to complete. (CTRL+C to force quit)`. That is a **polite** stop. A second Ctrl+C would end it at once, and the letter would be lost.

## 4. Make it break

Not every stop is polite. A program can crash, the memory can run out, or the power can fail.

[step2_breaks.py](step2_breaks.py) shows it. It starts a server of its own and lets three members join: Asha, Ravi and Mina. Ravi's mail service is broken. Soon after Mina has joined, it kills the
server without any warning:

```bash
uv run python lessons/lesson_23_background/step2_breaks.py
```

```text
letter sent to Asha
201 {"message":"Welcome, Asha. A letter is on its way"}
201 {"message":"Welcome, Ravi. A letter is on its way"}
201 {"message":"Welcome, Mina. A letter is on its way"}
The server is gone. Who got a letter?
```

(The first line may stand in another place. Two programs write into the same terminal.)

All three got the same promise. Only Asha got a letter.

- **Ravi's letter failed**, and nobody tried again. The answer had already left, so the member will never know. (Uvicorn normally prints the
  error in the terminal. This program switches that off, to keep the output short.)
- **Mina's letter disappeared.** The note was only in the memory of the app.

There is no trace of either in our data. If a member asks, we cannot even find out what happened.

## 5. Make it right

[step3_better.py](step3_better.py) builds a small queue, so that you can see every part. Each job is one file, and the folder tells its state:

```mermaid
flowchart LR
    N["add"] --> W["waiting/"]
    W -->|worker takes it| K["working/"]
    K -->|done| D["file is deleted"]
    K -->|failed, tries left| W
    K -->|failed 3 times| F["failed/"]
```

### Write first, then promise

```python
def add(self, name: str) -> str:
    """Write the job down. Only then may we promise it."""
    job_id = uuid.uuid4().hex
    self._save({"id": job_id, "name": name, "tries": 0})
    return job_id
```

`uuid.uuid4().hex` is a long random number, written as text. `_save` is another method of the class. It writes the job into `waiting`. The `_` at the beginning means: only for use
inside this class.

The web app, [web.py](web.py), calls `add` and then answers with status **202**. That means "accepted, but not done yet". It is more honest than 201.

### The worker

The worker is a **separate program**. It repeats: take a job, do it, delete it. This is the heart of the method `work_once(self, do_job)`. `do_job` is the function that does the real work.

```python
for place in sorted(self.waiting.glob("*.json")):
    mine = place.rename(self.working / place.name)
    ...  # read the job from the file
    try:
        do_job(job)
    except Exception as error:
        job["tries"] += 1
        job["error"] = repr(error)
        if job["tries"] < LARGEST_NUMBER_OF_TRIES:
            self._save(job)
        else:
            (self.failed / place.name).write_text(json.dumps(job))
    mine.unlink()
    return True
return False
```

- `glob("*.json")` finds all files in the folder whose names end with `.json`. `rename` moves a file. `unlink` deletes it.
- `read_text` and `write_text` read and write a whole file as text.
- `sorted` puts the names in order. The names are random, so the oldest job is **not** always first.
- `True` means "I did a job", and `False` means "nothing was waiting". At the end of the file, `while True:` repeats this until you stop the program.
- `repr(error)` is the error as text, with its type.
- A job that fails goes back into the queue. After three tries, it goes to `failed`, where a **person** can look at it.
- Here `except Exception` is right. We do something with the error: we write it down and try again.

When the worker starts, it calls `bring_back_unfinished()`. That moves jobs from `working` back to `waiting`. They belong to a worker that crashed.

A file that cannot be read goes to `failed` too. Otherwise, one damaged note would stop the worker at every start.

### Try it

You need two terminals. Start the web app in the first:

```bash
uv run uvicorn lessons.lesson_23_background.web:app
```

In `/docs`, let Asha and Ravi join. Then stop the web app with Ctrl+C. **No worker was running yet**, and the web app is gone now too. Look into `practice/letters/waiting`: there are two files.

Now start the worker:

```bash
uv run python lessons/lesson_23_background/step3_better.py
```

```text
The worker is waiting for letters. Ctrl+C stops it.
letter sent to Asha
```

Ravi's job is now in `practice/letters/failed`. The file holds his name, the number of tries, and the reason. Nothing disappeared.

Press Ctrl+C to stop the worker. It ends with a `KeyboardInterrupt`, which is Python's name for Ctrl+C. Uvicorn stops politely, but our small worker does not: it
may stop in the middle of a letter.

**Why it works:** the note exists before the promise, and it is deleted only after the work. If a **program** crashes at any moment, the note is still somewhere.

### The price: a job may be done twice

Imagine that the worker sends a letter, and crashes just before it deletes the note. The next worker finds the note, and sends the letter **again**.

We must choose: **at most once** (a job may be lost) or **at least once** (a job may be repeated). Queues usually choose the second. So a job should do no harm when it is repeated. A second letter is
annoying. A second payment is much worse. Lesson 40 shows how to make a repeat harmless.

### Do not use this queue in a real app

It is a model for learning, and it has real gaps:

- **All three tries happen within a moment.** If the mail service is down for one minute, every waiting letter lands in `failed`. A real queue waits longer and longer between tries.
- **Nothing stops you from starting a second worker.** It would send letters twice, and one of the two would crash.
- **A power failure is worse than a crash.** The disk may not have stored the last note yet. A real queue waits until it has.
- **A crash is not counted as a try.** A job that always crashes the worker comes back for ever.

Lesson 83 builds a real one.

## 6. Make it fast

```bash
uv run python lessons/lesson_23_background/measure.py
```

On our computer (6 cores, 14 GB of memory, Python 3.14.4), the visitor waited:

| Way | Time until the answer | After a crash |
|---|---|---|
| Send the letter first | 3,005.0 ms | The visitor sees an error, but does not know whether the letter left |
| Background task | 4.8 ms | The letter is lost |
| Write a job down | 4.7 ms | The letter is still in the queue |

Writing a small file costs almost nothing here. A real queue also waits until the disk has stored the note, and that costs more. But it is still far less than three seconds.

**One more limit:** a normal `def` background task uses one of the 40 helper threads of lesson 20. A hundred slow letters can make your pages wait.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| Do it before the answer | The visitor waits | When it is slow, and the visitor does not need the result |
| A background task | It can disappear without a trace | For anything you have promised |
| A job queue | A second program that must run and be watched | For small things that may be lost |

**A simple test:** if it disappears, will somebody complain? Then write it down.

Good for a background task: counting a page view, or tidying up a temporary file. Good for a queue: letters, payments, reports, long imports.

## What changed in the Smart Library

Nothing yet. It sends no letters. When it does work that must not be lost, it will use a queue in the database.

## Remember

- "Later" must be stored somewhere. Memory is not a safe place.
- Write first, then promise.
- Try again, but not for ever. Keep what failed for a person.
- A job may run twice. Make that harmless.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/fastapi/docs/en/docs/tutorial/background-tasks.md`, about `BackgroundTasks` and its limits
- All answers and numbers came from real runs. A second run of [measure.py](measure.py) gave 3,005.0, 4.7 and 4.5 ms.
- [test_lesson.py](test_lesson.py) checks the behaviour, including the crash. You do not need to read it yet.
