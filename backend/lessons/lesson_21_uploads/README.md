# Lesson 21: File uploads (optional)

After this lesson you can accept a file without filling the memory, and without letting a visitor choose where you write.

This lesson is **optional**. No later core lesson needs it.

## 1. The problem

The library wants a picture of each book's cover. Visitors should send it.

A file is different from the JSON we know. It can be very large. It brings its own name. And it can be something else than it claims to be.

All three come from the visitor, and a visitor may be a stranger with bad plans.

## 2. First principles

JSON is made for text. Files are bytes, so browsers send them in another format, called **multipart form data**. The body is cut into parts. Each part has a small
header and then the bytes. A line of text, the border, stands between the parts.

FastAPI reads this format for you. While the file arrives, it stays in memory if it is small. Above 1 MB it goes into a temporary file. Your
function starts only when the whole file has arrived.

So there are three questions, and the visitor's answer to none of them can be trusted:

| Question | What the visitor says | What we do |
|---|---|---|
| How big is it? | Anything | Set a limit before we read |
| What is it? | "A picture" | Look at the bytes |
| What is its name? | Anything | Choose our own |

**In the library:** somebody hands a parcel over the counter. You weigh it, you open it, and you put **your** number on it.

**Where this picture stops being accurate:** a clerk sees at once that a parcel is too large for the door. A server notices only while the bytes come in.

## 3. Make it work

From [step1_works.py](step1_works.py):

```python
@app.post("/covers")
def add_cover(cover: UploadFile) -> dict[str, str | int | None]:
    return {"name": cover.filename, "type": cover.content_type, "bytes": cover.size}
```

`UploadFile` comes from `fastapi`. It needs the package `python-multipart`, which is in our project since this lesson.

```bash
uv run uvicorn lessons.lesson_21_uploads.step1_works:app --reload
```

Open http://127.0.0.1:8000/docs. `POST /covers` now has a button to choose a file. Send any picture. You see its name, its type and its size.

**The name and the type are only claims.** They come from the visitor.

Press Ctrl+C to stop the server.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) saves the file:

```python
content = cover.file.read()
place = FOLDER / cover.filename
place.write_bytes(content)
```

`FOLDER` is `practice/uploads/covers`, inside `backend`. Git ignores `practice`. As in lesson 5, `/` joins a folder and a name. `write_bytes` writes bytes to a file,
and **replaces** a file that is already there.

```bash
uv run uvicorn lessons.lesson_21_uploads.step2_breaks:app --reload
```

In a second terminal, a small program sends four files. It uses port 8000:

```bash
uv run python lessons/lesson_21_uploads/send_files.py
```

```text
a good picture: 201 {"saved":"practice/uploads/covers/dune.png"}
a program with a picture's name: 201 {"saved":"practice/uploads/covers/dune.png"}
a name that leaves the folder: 201 {"saved":"practice/uploads/covers/../settings.txt"}
a file of 20 MB: 201 {"saved":"practice/uploads/covers/large.png"}
```

(Our "good picture" has only the correct beginning of a picture, so you cannot open it. To save a real one, send it from `/docs`.)

Everything is accepted, and everything is wrong:

1. The second file has the same **name** as the first, so the good picture is gone. And it is not a picture.
2. The third file is called `../settings.txt`. In a path, `..` means "one folder up". Look into `practice/uploads`: the file is **outside** the folder `covers`. With
   more `../`, a stranger could write over your own code. This attack is called **path traversal**.
   A name that begins with `/` is just as bad: Python then forgets `FOLDER` completely. So do not try to repair a name. Choose your own.
3. The 20 MB file was read into memory at once. Lesson 20 taught that 40 such functions can run at once. Together
   they would need 40 × 20 = 800 MB.

Press Ctrl+C in the first terminal.

## 5. Make it right

[step3_better.py](step3_better.py) answers the three questions itself:

```python
LARGEST = 2 * 1024 * 1024
PNG_START = b"\x89PNG\r\n\x1a\n"


@app.post("/covers", status_code=201, max_body_size=LARGEST)
def add_cover(cover: UploadFile) -> dict[str, str]:
    """Save a PNG picture under a name that we choose."""
    if cover.file.read(len(PNG_START)) != PNG_START:
        raise HTTPException(status_code=415, detail="Please send a PNG picture")
    cover.file.seek(0)

    FOLDER.mkdir(parents=True, exist_ok=True)
    name = f"{uuid.uuid4().hex}.png"
    with (FOLDER / name).open("wb") as target:
        shutil.copyfileobj(cover.file, target)
    return {"saved": name}
```

- **The size.** `max_body_size` is a limit for the whole body, in bytes. The border and the small headers count too. Computers often count 1 KB as 1,024 bytes, and
  1 MB as 1,024 KB, so `LARGEST` is 2 MB. FastAPI stops reading when the limit is reached, and answers **413**, "too
  large". Our function does not even start. A check inside the function would come too late.
- **The content.** Every PNG picture begins with the same eight bytes. `\x89` is one byte written as a code, because it is not a letter. `\r`, `\n` and `\x1a` are single bytes
  too. We read eight, and compare. Status **415** means "I do not accept this kind of file". `seek(0)` goes
  back to the beginning, so that the first bytes are saved too.
- **The name.** `uuid.uuid4().hex` is a long random name. We never use the visitor's. `mkdir(parents=True, exist_ok=True)` makes the
  folder and those above it, and does not complain if it exists.
- **The memory.** `shutil.copyfileobj` copies in small pieces. `"wb"` opens a file to write bytes.

Start it, and run `send_files.py` again:

```bash
uv run uvicorn lessons.lesson_21_uploads.step3_better:app --reload
```

```text
a good picture: 201 {"saved":"3de4be4ef92e4c039ca3b28c3b9f6cbf.png"}
a program with a picture's name: 415 {"detail":"Please send a PNG picture"}
a name that leaves the folder: 201 {"saved":"517c9a3671aa45d584255f96228a5fb7.png"}
a file of 20 MB: the server stopped listening
```

Your names will be different. The server closes the door while we are still sending, so our program often cannot read the answer.
Look in the first terminal: there stands the 413.

**Without any limit, FastAPI accepts a body of any size.** `FastAPI(max_body_size=...)` sets a limit for all routes at once. A route with its own limit may then differ.

**Why it works:** nothing that the visitor claims decides anything.

**What it does not do:** the first eight bytes prove only how the file **begins**. A bad file can have a good beginning. For real safety, open the picture with an image package and save
it again. And never keep uploads in a folder from which programs are started.

Press Ctrl+C to stop the server. You may delete the folder `practice/uploads` after the exercises.

## 6. Make it fast

This time we measure memory, not time. [measure.py](measure.py) sends one file of 100 MB to a real server. It works on Linux only:

```bash
uv run python lessons/lesson_21_uploads/measure.py
```

| How we copy the file | More memory in the server |
|---|---|
| `file.read()`, all at once | 100.8 MB |
| `shutil.copyfileobj`, in pieces | 2.8 MB |

With pieces, the server program itself needs almost nothing.

**But the file must still be somewhere.** For a moment it exists twice: as the temporary file, and as our own. The temporary file is in the folder `/tmp`. On some systems, and on
our computer too, `/tmp` is itself kept in **memory**, not on the disk. You can check yours, on Linux:

```bash
findmnt -T /tmp
```

If the third column says `tmpfs`, it is in memory. So copying in pieces is good, but only the size limit really protects the computer.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| Uploads through your app | Your server carries every byte | With many large files. Special storage services take them directly from the visitor |
| Files on your own disk | You must back them up, and a second server does not see them | When the app runs on several computers |
| A strict limit | Some honest visitors are refused | Choose it after looking at real files |

## What changed in the Smart Library

Only one package was added. The app has no uploads, because this lesson is optional.

## Remember

- The size, the type and the name are claims by a stranger.
- Set the limit on the route, not inside the function.
- Never use the visitor's file name as a path.
- Copy in pieces.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/fastapi/docs/en/docs/tutorial/request-files.md`, about `UploadFile`
- `reference/fastapi/docs/en/docs/advanced/request-body-limits.md`, about `max_body_size`
- The installed Starlette 1.11.2: files above 1 MB go to a temporary file
- [OWASP File Upload Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)
- All answers and numbers came from real runs. A second run of [measure.py](measure.py) gave 101.0 and 2.6 MB.
- [test_lesson.py](test_lesson.py) checks the behaviour. You do not need to read it yet.
