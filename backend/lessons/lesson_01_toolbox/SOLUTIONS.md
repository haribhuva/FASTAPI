# Lesson 1: Solutions

## Easy

```bash
uv tree --package fastapi --depth 1
```

```text
fastapi v0.168.4
├── annotated-doc v0.0.7
├── anyio v4.16.0
├── opentelemetry-api v1.46.2
├── pydantic v2.14.4
├── starlette v1.11.2
├── typing-extensions v4.16.0
└── typing-inspection v0.4.5
```

1. Version `1.11.2`.
2. FastAPI needs it. We asked for FastAPI, and uv also installed FastAPI's dependencies.

## Medium

1. The program divided by zero. The last line says so.
2. It crashed on line 4, inside `average_pages`.
3. Line 12 passed in `0` as the number of books.
4. Ask: "Why are there no books in this report?" Perhaps the list is really empty, or
   perhaps it failed to load. Line 4 only shows where the problem became visible.

## Hard

It prints `Total pages: 322`. No book has minus 288 pages, so the total is wrong. Nothing
warns you, so somebody may trust it. A crash at least tells you to look.

The program needs to check that each number of pages is not below zero.

**A look ahead.** You are not expected to write this yet. After lesson 3 it will be easy to
read:

```python
        try:
            number = int(pages)
        except ValueError as error:
            message = f"Book {position}: '{pages}' is not a whole number of pages"
            raise ValueError(message) from error
        if number < 0:
            raise ValueError(f"Book {position}: pages cannot be negative")
        total = total + number
```

First we check that the value is a number. Then we check that the number makes sense.
Those are two different questions, and good programs ask both.

## Quiz

1. A package that your project, or another package, needs in order to work.
2. `pyproject.toml` lists what we ask for. `uv.lock` records the exact version of every
   package that was chosen, including the dependencies of our dependencies.
3. Check that you started the command with `uv run`. If you did, run `uv sync`.
4. The last line says what went wrong. The lines above show where, and how we got there.
5. No. It only keeps packages separate. Code inside it can still read and change your
   files, so install only packages you trust.
