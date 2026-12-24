# Lesson 21: Exercises

Use only your own computer for these.

## Easy: what could go wrong?

For each line, name the problem.

1. `place = FOLDER / cover.filename`
2. `content = cover.file.read()`
3. `if cover.content_type == "image/png":` as the only check

## Medium: text files only

In `my_notes.py` in this folder, write `POST /notes`. It takes a file called `note`, and answers with the number of lines:
`{"lines": 3}`.

- Limit the whole body to 10 KB (`10 * 1024` bytes). The file itself must then be a little smaller.
- `note.file.read().decode()` gives the text. Here it is fine to read everything at once. Why?
- If the bytes are not text, `.decode()` raises a `UnicodeDecodeError`. Answer 415 then.
- `len(text.splitlines())` counts the lines.

Try it in `/docs` with a text file, and then with one of the small `.png` files in `practice/uploads/covers`, which step 3 saved.

## Hard: test the door

In `test_my_notes.py`, write three tests: a good note, a note that is too large (413), and bytes that are not text (415). The test client sends a file like this:

```python
client.post("/notes", files={"note": ("any-name.txt", b"one\ntwo")})
```

`b"\xff\xfe\xfa"` is an example of bytes that are not text. `b"x" * 20_000` makes 20,000 bytes.

## Quiz

1. Why is `max_body_size` better than a check inside the function?
2. What does `../` do in a file name?
3. Why do we call `seek(0)`?
4. Two visitors send `dune.png`. What happens in step 2, and what in step 3?
5. Do the first eight bytes prove that a file is a harmless picture?
