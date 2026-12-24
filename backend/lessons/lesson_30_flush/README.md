# Lesson 30: Autoflush, flush, commit, refresh and expiry

After this lesson you can say at which moment your data is sent, saved and read again.

## 1. The problem

You make a new book in Python. You have not filled in the author yet. You only ask a harmless question: "is there a book with this title already?" And the program stops with an error about the missing author. You did not save anything!

Somewhere else, a program saves 200 books. It needs three and a half seconds, and nobody knows why.

Both come from one question: **when** does the Session talk to the database?

## 2. First principles

A change has to travel through two doors:

```mermaid
flowchart LR
    A["Object<br/>in Python"] -->|flush| B["Open transaction<br/>in the database"]
    B -->|commit| C["Final.<br/>Everybody sees it"]
    B -->|rollback| D["As if it had<br/>never happened"]
```

- **Flush:** the Session sends the collected changes as SQL. The database knows them now, but only **our** transaction sees them. Nothing is final.
- **Commit:** now it is final.

A `commit()` always does a flush first. So you often need only the commit.

**In the library:** with a flush, you hand your corrections to the archivist, who writes them in pencil. With a commit, they are written in ink. With a rollback, the pencil is rubbed out.

**Where this picture stops being accurate:** everybody in the archive could read the pencil. In a database, other transactions normally cannot.

The way back has two words too:

- **Expire:** the Session marks its copy as old. The next time you read an attribute, it asks the database again.
- **Refresh:** read again right now. You know this from lesson 29. A change of this object that was not sent yet is lost. If you want to keep it, call `flush()` first.

After each commit, the Session **expires** all its objects. The transaction is over, and from now on others may change those rows. So the old copies cannot be trusted any more.

## 3. Make it work

[step1_works.py](step1_works.py) shows which SQL is sent after each step. `-` means: nothing was sent.

```bash
uv run python -m lessons.lesson_30_flush.step1_works
```

```text
after add                   -
  number of the book: None
after flush                 INSERT
  number of the book: 3
  another visitor sees: ['Dune', 'Emma']
after a change              -
after a question            UPDATE SELECT
  the answer: 4
after commit                -
  title: Kim
after reading the title     SELECT
```

Read it line by line:

1. `add` sends nothing. The book has no number yet, because the database chooses it.
2. `flush` sends the `INSERT`. Now the book has its number, 3. But another visitor still sees only two books.
3. A change of an attribute sends nothing.
4. We ask a question with `select`. Before it, the Session sends our change **by itself**. This is called **autoflush**. Without it, the answer would be wrong: the database would not know about our change.
5. The commit has nothing left to send. It only makes everything final. (Our list does not show the word `COMMIT`.)
6. After the commit, the book is expired. So reading `kim.title` needs a new `SELECT`.

**When do you need `flush()` yourself?** Mostly in one case: you need the number of a new row, and the job is not finished yet.

## 4. Make it break

```bash
uv run python -m lessons.lesson_30_flush.step2_breaks
```

```text
1. a question sends an unfinished book
   NOT NULL constraint failed: books.author
2. reading after the commit and the end of the session
   Instance <Book at 0x7b2509e45cd0> is not bound to a Session
3. a commit in a loop
   books: 50 commands: 149
```

(The number after `0x` is different each time.)

**1. The unfinished book.** From [step2_breaks.py](step2_breaks.py):

```python
book = Book(title=title)  # the author is still missing
session.add(book)
question = select(func.count()).select_from(Book).where(Book.title == title)
if session.scalars(question).one() == 0:
    book.author = author
```

The question starts an autoflush. It sends the book without an author, and the table refuses it. The error appears at the line of the **question**, and so it is hard to understand. Our program prints only the end of the message. The full one begins with "raised as a result of Query-invoked autoflush". That is your clue: a question has sent something too early. (`select_from(Book)` names the table, because `func.count()` alone does not say
which rows to count.)

**2. Too late.** After the commit, `dune` is expired. Then the Session was closed. Now we read `dune.title`. The object wants to ask the database, but it has no Session any more: `DetachedInstanceError`. You will meet this error often.

**3. A commit in a loop.** Each commit expires **all** objects. So for each book, the program reads it, writes it, and reads its title again. That is 149 commands for 50 books. (Not 150: the first book had just been read.)

## 5. Make it right

From [step3_better.py](step3_better.py).

**First ask, then make the object, complete:**

```python
question = select(func.count()).select_from(Book).where(Book.title == title)
if session.scalars(question).one() > 0:
    return None
book = Book(title=title, author=author)
session.add(book)
session.flush()  # we need the number now, but the job is not finished yet
return book
```

If you must ask in the middle of it, switch autoflush off for that question:

```python
with session.no_autoflush:
    number = session.scalars(question).one()
```

Then only the question is sent, and your changes wait.

(Two visitors could still ask at the same moment, and both add the book. Only a `UNIQUE` rule in the table prevents that for certain.)

**One commit, at the end of the job, and read before it:**

```python
for book in books:
    book.copies += 1
titles = [book.title for book in books]
session.commit()
return titles
```

**If you need objects after the end of the Session,** switch the expiry off:

```python
new_session = sessionmaker(engine, expire_on_commit=False)
```

Then the objects keep their last values after a commit. In a web app, that is practical: you commit, and then you still need the object for the answer. The price is that the values can be old. For the short time of one answer, that is fine.

```bash
uv run python -m lessons.lesson_30_flush.step3_better
```

```text
new book: 3
again: None
after the end: Dune 3
books: 50 commands: 1
```

One command instead of 149. All 50 books change the same column, so the Session sends one `UPDATE` with 50 sets of values.

## 6. Make it fast

```bash
uv run python -m lessons.lesson_30_flush.measure
```

We added one copy to each of 200 books, on our computer (6 cores, 14 GB of memory, Python 3.14.4):

| Way | Commands | Time |
|---|---|---|
| A commit for each book | 599 | 3,446.3 ms |
| One commit at the end | 1 | 25.6 ms |

That is about 130 times faster. Most of the time is spent on the 200 commits. Each one waits for the disk, as you saw in lesson 27.

It is also **more correct**. If the program stops at book 100, the first way leaves half of the work done, and nobody knows which half.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| Autoflush, the default | An unfinished object can be sent too early | With `no_autoflush`, for one question in between |
| `expire_on_commit=True`, the default | More questions after each commit | In a web app, where a request ends after its commit |
| `expire_on_commit=False` | Values can be old | In a program that goes on with the same objects for a long time |
| One commit for a very large job | A long transaction, and everything is lost after an error | For 100,000 rows. Then commit in portions (lesson 45) |

**Do not switch autoflush off for the whole app.** Then your questions do not see your own changes, and the mistakes are harder to find than this one error.

## What changed in the Smart Library

Nothing yet. But we know now what the app needs: one Session for each request, one commit at the end, and `expire_on_commit=False`. The next lesson builds it.

## Remember

- Flush sends. Commit makes it final.
- A question sends your changes first: autoflush.
- After a commit, objects are expired, and are read again.
- One job, one commit. Never commit in a loop without a reason.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/sqlalchemy/doc/build/orm/session_basics.rst`, about flush, autoflush, commit and `expire_on_commit`
- `reference/sqlalchemy/doc/build/orm/session_state_management.rst`, about expire and refresh
- The numbers came from real runs. A second run of [measure.py](measure.py) gave 3,536.7 and 26.8 ms.
- [test_lesson.py](test_lesson.py) checks the claims. You do not need to read it.
