# Lesson 23: Solutions

## Easy

1. Before the answer. The visitor needs to know it.
2. A queue. Somebody will complain if it is lost.
3. A background task. One lost visit does not matter.
4. A queue. It is long, and somebody is waiting for the report.
5. A background task. If it is lost, you can tidy up later.

## Medium

```python
from pathlib import Path

from fastapi import BackgroundTasks, FastAPI

app = FastAPI(title="Diary")

DIARY = Path("practice/diary.txt")


def write_line(name: str) -> None:
    DIARY.parent.mkdir(exist_ok=True)
    with DIARY.open("a") as file:
        file.write(f"{name} was here\n")


@app.post("/visits/{name}")
def visit(name: str, tasks: BackgroundTasks) -> dict[str, str]:
    tasks.add_task(write_line, name)
    return {"message": f"Hello, {name}"}
```

```bash
uv run uvicorn lessons.lesson_23_background.my_diary:app
```

For a diary, it is good enough. For bills, it is not: a lost line would be lost money. Then write the line **before** you answer. Writing one line is quick, so nobody has to wait.

`DIARY.parent` is the folder of the file, here `practice`.

## Hard

```python
from pathlib import Path

import pytest

from lessons.lesson_23_background.step3_better import JobQueue


def test_a_letter_can_be_sent_twice(tmp_path: Path) -> None:
    sent = []

    def send_and_crash(job: dict) -> None:
        sent.append(job["name"])
        raise KeyboardInterrupt

    def send(job: dict) -> None:
        sent.append(job["name"])

    queue = JobQueue(tmp_path)
    queue.add("Mina")
    with pytest.raises(KeyboardInterrupt):
        queue.work_once(send_and_crash)

    new_worker = JobQueue(tmp_path)
    new_worker.bring_back_unfinished()
    new_worker.work_once(send)
    assert sent == ["Mina", "Mina"]
```

```bash
uv run pytest lessons/lesson_23_background/test_my_queue.py
```

The name is in the list twice.

One idea: give the mail service the job's `id` too. If the service has already seen that number, it sends nothing. The service must support this. On our own side, we could write down which numbers are finished,
but we could still crash between sending and writing.

## Quiz

1. In the memory of the app.
2. In a polite stop, as Uvicorn does it, the program finishes its work first. In a crash, it has no time for anything.
3. 202 means "accepted, but not done yet". That is the truth.
4. If the worker crashes, the note is still there, and the next worker finds it.
5. Some jobs can never succeed. They would use up time for ever, and nobody would hear about the problem.
