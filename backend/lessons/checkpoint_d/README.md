# Checkpoint D: private notes

You have finished lessons 49 to 69. First answer the review quiz in the [roadmap](../../ROADMAP.md). Then build this feature yourself, in the real Smart Library.

There is no solution in this folder, on purpose. Try first. Then ask for a review of your work.

## The task

Members want to write private notes on books: "Page 112 is wonderful." **Only the writer may see a note.** Not even a librarian may. Write `app/notes.py`, with its table in `app/models.py`, and your own migration.

| Request | What it does | Good answer | If it fails |
|---|---|---|---|
| `POST /notes` with `book_id` and `text` | Write a note | 201 and the note | 404 if the book is missing, 409 `too_many_notes` if I have 500 already |
| `GET /notes` | My notes, the newest first, with `limit` and `before`, as in `GET /loans` | 200 and a list | |
| `GET /notes/{note_id}` | One note | 200 | 404 |
| `PUT /notes/{note_id}` with `text` | Change the text | 200 and the note | 404 |
| `DELETE /notes/{note_id}` | Delete it | 204 | 404 |

The rules:

- Without a login, all five answer 401.
- The note of another member looks **exactly** like a note that does not exist: the same status, and the same body.
- The owner comes from the session. A body with `member_id` is refused.
- A text has 1 to 2,000 letters. Spaces at both ends are cut off first, so only spaces are an empty text.
- One member has at most 500 notes. Otherwise somebody fills our database.
- The text of a note never appears in our log.

## First the attacker

This time, begin with the tests. Write `app/test_notes.py` **before** `app/notes.py`:

1. Draw a small threat model, as in lesson 64: a table with at least five lines "What can go wrong? | What do we do? | Test". Put it at the top of the test file as a comment.
2. Write a test for each line. `act_as(ASHA)` and `act_as(BEN)` from `app/test_permissions.py` show how to change the member. The members must also exist in the database, as in the fixture `two_members` there.
3. Build a **careless** version of the routes, which finds a note only by its number. See the tests with Ben and the librarian fail.
4. Now write the rule, and see them pass.
5. Then break the other rules, one at a time: allow unknown fields, take away the length, take away the limit, write the text into the log. Each time, one test must turn red. If all stay green, that test finds nothing. Repair it.

Test at least:

- Ben reads, changes and deletes the note of Asha, by its number. After each try, Asha's note is **unchanged**.
- a librarian tries the same
- Ben's list does not contain Asha's note
- a body with `member_id`
- a text that is too long, and an empty one
- the 501st note. (Do not send 500 requests. Put the rows into the database with `new_session`.)
- the words of a note are not in `caplog.text`, also after an error

## Think before you write

Write one or two sentences for each, as a comment in your code:

1. In how many places does your code decide whose note it is? Can it be **one**? (lesson 58)
2. Two requests write the 500th and the 501st note at the same moment. Do you need a lock here, as for the loans? Decide, and give a reason. There is more than one good answer. (lesson 64)
3. What happens to the notes when a book is deleted? Try it as a librarian: which answer do you see, and is it true? And if a member leaves the library?
4. The administrator of the database can read all notes. Is that acceptable? What would encryption cost here, and what would it not solve? (lesson 62)

## Where to look again

| For | Lesson |
|---|---|
| Who is logged in: `CurrentMember` | 54 |
| The list of all routes in `app/test_permissions.py`. It turns red when you add yours | 57 |
| The owner inside the question | 58 |
| Threat model and limits | 64 |
| What may be in the log | 67 |
| Migrations | 37 |
| An index for "my notes, the newest first" | 41, 44 |

## You are done when

- [ ] `uv run pytest app` passes, and `TEST_ON=postgres uv run pytest app/test_notes.py` too
- [ ] you have **seen** each attacker's test fail once
- [ ] the migration works up and down, and `uv run alembic check` finds nothing to do
- [ ] all five routes are in the list in `app/test_permissions.py`
- [ ] you went through the ten lines of [lesson 69](../lesson_69_api_top10/README.md) for your new routes
- [ ] you can explain every line to a friend
