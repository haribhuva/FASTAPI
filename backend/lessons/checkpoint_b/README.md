# Checkpoint B: a reading list

You have finished lessons 8 to 24. First answer the review quiz in the [roadmap](../../ROADMAP.md). Then build this small API yourself.

There is no solution in this folder, on purpose. Try first. Then ask for a review of your work.

## The task

A visitor keeps a list of books that they want to read. Write the API in `reading_list.py`, in this folder. It needs no database: a dictionary is enough.

| Request | What it does | Good answer | If it fails |
|---|---|---|---|
| `POST /items` | Add a book | 201 and the new item | 422 for bad data |
| `GET /items` | List the books | 200 and a list | 422 if `finished` is not true or false |
| `POST /items/{item_id}/finish` | Mark a book as finished | 200 and the item | 404 if it is missing, 422 if the id is not a number |

The rules:

- The visitor sends a `title`, an `author`, and if they like a `private_note`.
- A title and an author must not be empty. Only spaces count as empty too. And a title has at most 200 characters.
- The **app** chooses the `id`, and a new book is not finished. A visitor who sends `id` or `finished` with a new book gets a 422.
- An answer shows `id`, `title`, `author` and `finished`. It **never** shows the `private_note`. This includes the 422 answers.
- `GET /items?finished=true` shows only finished books, and `false` only the others. Without it, the list shows all.
  Hint: `finished: bool | None = None` means true, false, or not given. `if finished is not None:` asks whether the visitor gave it.
- Marking a book twice does no harm. The second answer is the same as the first.

## Decide this yourself

Write one sentence for each, as a comment in your code:

1. `def` or `async def`? Why?
2. Can two visitors who add a book at the same moment get the same `id`? What prevents it?

## Where to look again

| For | Lesson |
|---|---|
| Path, query and body | 9 |
| Validation | 10 |
| Separate input and output models | 11 |
| Clear errors, and a 422 that does not repeat the input | 17 |
| `def`, `async def` and locks | 19 and 20 |
| Fixtures and overrides | 24 |

## The tests

In `test_reading_list.py`, write at least six tests. Begin with `from lessons.checkpoint_b.reading_list import app`.

Each test stands alone. So write a fixture that empties your dictionary before each test, or use a store with an override, as in lesson 24. If you count the ids separately, start that counter again too.

Test at least:

1. adding a book, and finding it in the list
2. a title that is empty
3. a visitor who sends `finished` or `id`
4. a private note, which appears in **no** answer, not even when the author is missing
5. finishing a book twice
6. finishing a book that does not exist

Run the app and the tests from `backend`:

```bash
uv run uvicorn lessons.checkpoint_b.reading_list:app --reload
uv run pytest lessons/checkpoint_b
```

## You are done when

- [ ] you have tried all three requests in `/docs`
- [ ] all your tests pass, and each one also passes alone
- [ ] at least one test turns red when you damage a rule on purpose
- [ ] you can explain every line to a friend
