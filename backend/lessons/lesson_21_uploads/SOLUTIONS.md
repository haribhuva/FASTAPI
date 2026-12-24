# Lesson 21: Solutions

## Easy

1. Path traversal, and files with the same name replace each other.
2. The whole file goes into memory.
3. The type is only a claim by the visitor.

## Medium

```python
from fastapi import FastAPI, HTTPException, UploadFile

app = FastAPI(title="Notes")


@app.post("/notes", max_body_size=10 * 1024)
def count_lines(note: UploadFile) -> dict[str, int]:
    try:
        text = note.file.read().decode()
    except UnicodeDecodeError:
        raise HTTPException(status_code=415, detail="Please send text") from None
    return {"lines": len(text.splitlines())}
```

```bash
uv run uvicorn lessons.lesson_21_uploads.my_notes:app --reload
```

Reading everything at once is fine, because `max_body_size` already promises that it is small.

`from None` tells Python not to show the first error together with the new one. It also works without it.

## Hard

```python
from fastapi.testclient import TestClient

from lessons.lesson_21_uploads.my_notes import app

client = TestClient(app)


def test_the_lines_are_counted() -> None:
    response = client.post("/notes", files={"note": ("a.txt", b"one\ntwo")})
    assert response.json() == {"lines": 2}


def test_a_large_note_is_refused() -> None:
    response = client.post("/notes", files={"note": ("a.txt", b"x" * 20_000)})
    assert response.status_code == 413


def test_other_bytes_are_refused() -> None:
    response = client.post("/notes", files={"note": ("a.txt", b"\xff\xfe\xfa")})
    assert response.status_code == 415
```

```bash
uv run pytest lessons/lesson_21_uploads/test_my_notes.py
```

## Quiz

1. FastAPI stops reading at the limit. When our function starts, the whole file has already arrived.
2. It goes one folder up, so a file can land outside the folder you chose.
3. We have already read the first eight bytes. Without `seek(0)`, they would be missing in the saved file.
4. In step 2, the second replaces the first. In step 3, each gets its own random name.
5. No. They prove only how it begins.
