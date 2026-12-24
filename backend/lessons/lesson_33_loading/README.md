# Lesson 33: N+1 queries and loading strategies

After this lesson you can find a page that sends hundreds of questions to the database, and turn them into a few.

## 1. The problem

A page shows the 100 newest loans: who has which book. On your computer, with three loans, it is quick. In the real library, it is slow, and the database is always busy.

The code looks harmless. There is one `select`, and a loop. Nobody sees the other 200 questions.

## 2. First principles

In lesson 32, `loan.book` gave us the book of a loan. Where did it come from? The first question brought only the loans. When you touch `loan.book` for the first time, SQLAlchemy quickly fetches it. This is called **lazy loading**: fetch it only when somebody needs it.

For **one** loan, that is clever. In a loop, it is a disaster:

- 1 question for the list of loans
- then 1 more for **each** loan

For N loans, that makes **N + 1** questions. That is why it is called the **N+1 problem**. With a book **and** a member, it can be 2N + 1. (Something that is on the desk already is not fetched again.)

**In the library:** you need 100 books from the archive. You walk there, take one, and walk back. A hundred times. It would be better to hand in **one list**.

**Where this picture stops being accurate:** after one such walk, you would notice it. A program never complains. You must count.

## 3. Make it work

[library.py](library.py) fills a library with 200 books, 2,000 members, 2,000 reviews and 2,000 loans. Its `listen(engine)` writes down each command, as in lesson 29.

From [step1_works.py](step1_works.py):

```python
for loan in session.scalars(select(Loan).order_by(Loan.id).limit(3)):
    print(loan.member.name, "has", loan.book.title)
```

```bash
uv run python -m lessons.lesson_33_loading.step1_works
```

```text
Member 1 has Book 1
Member 2 has Book 2
Member 3 has Book 3
questions: 7
   FROM loans ORDER BY loans.id LIMIT ? OFFSET ?
   FROM members WHERE members.id = ?
   FROM books WHERE books.id = ?
   FROM members WHERE members.id = ?
   FROM books WHERE books.id = ?
   FROM members WHERE members.id = ?
   FROM books WHERE books.id = ?
```

(`OFFSET` means: skip so many rows first. Here it is 0.)

The answer is right. But look at the pattern: the same question again and again, with another number. **That is how you recognise N+1** in a log.

## 4. Make it break

```bash
uv run python -m lessons.lesson_33_loading.step2_breaks
```

```text
1. 100 loans: 100 lines
   questions: 201
2. 50 books with all reviews and loans: 50 books
   questions: 1
   rows from the database: 5000
```

**1. Too many questions.** 100 loans, 201 questions.

**2. Too many rows.** Somebody has heard of N+1, and now puts everything into one big question. From [step2_breaks.py](step2_breaks.py):

```python
select(Book).where(Book.id <= 50).options(
    joinedload(Book.reviews), joinedload(Book.loans)
)
```

`.options(...)` tells the question how to load. `joinedload` means: fetch this too, with a join.

There is only one question now. But each book has 10 reviews and 10 loans, and the join puts **each review next to each loan**: 10 × 10 = 100 rows for one book. For 50 books, that makes 5,000 rows, though there are only 1,000 reviews and loans. With 100 of each, one
book alone would make 10,000 rows. This is called a **cartesian product**.

(With a joined list, each book comes several times. So SQLAlchemy demands `.unique()` before `.all()`.)

## 5. Make it right

Say in advance what you need. There are two tools, and one simple rule:

| You need | Use | What it does |
|---|---|---|
| **One** thing: the book of a loan | `joinedload` | One question, with a join |
| **A list**: the reviews of a book | `selectinload` | A second question, for all books together |

From [step3_better.py](step3_better.py):

```python
question = NEWEST_LOANS.options(joinedload(Loan.member), joinedload(Loan.book))
```

A loan has exactly one book. So a join makes no extra rows.

```python
select(Book).where(Book.id <= 50).options(
    selectinload(Book.reviews), selectinload(Book.loans)
)
```

`selectinload` first asks for the books. Then it asks **one** question for all their reviews: `... WHERE reviews.book_id IN (1, 2, 3, ...)`. `IN` means: is one of these. And a third question fetches the loans. (For more than 500 books, it asks again for every 500.)

```bash
uv run python -m lessons.lesson_33_loading.step3_better
```

```text
1. 100 loans: 100 lines
   questions: 1
2. 50 books with all reviews and loans: 50 books
   questions: 3
   reviews: 500
   questions afterwards: 3
3. 'Loan.book' is not available due to lazy='raise'
```

The number of questions no longer depends on the number of loans. **That is the goal:** not always one question, but a **fixed** number.

### Forbid lazy loading

(In the file, `first()` takes the first result, or `None`.)

The third part uses `raiseload("*")`. It means: whoever touches something that was not loaded gets an **error**. So the mistake shows itself in your first test, and not after a year. You can also put it into a model for ever, with `relationship(lazy="raise")`.

### Prove it with a test

An N+1 problem gives the right answer. So a normal test does not find it. **Count the questions:**

```python
commands = listen(engine)
list_loans(session)
assert len(commands) == 1
```

## 6. Make it fast

```bash
uv run python -m lessons.lesson_33_loading.measure
```

On our computer (6 cores, 14 GB of memory, Python 3.14.4):

| Page | Way | Questions | Time |
|---|---|---|---|
| 100 loans | One by one | 201 | 207.9 ms |
| 100 loans | `joinedload` | 1 | 6.6 ms |
| 50 books with two lists | Both lists in one join | 1 | 123.0 ms |
| 50 books with two lists | `selectinload` | 3 | 24.6 ms |

Two things to learn here:

- The first repair makes the page about 30 times faster.
- **Fewer questions are not always faster.** Three small questions beat one that brings 5,000 rows.

SQLite is a file on the same computer, so its questions do not travel. With a database server, each question also makes a trip over the network. Then 201 questions hurt much more.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| Lazy loading, the default | One question for each touch | In every loop |
| `joinedload` | Wider rows | For lists, above all for two lists at once |
| `selectinload` | One more question for each list | For a single link such as `loan.book` it works, but a join is usually better |
| Loading everything, just in case | Time and memory for things that nobody uses | Always. Load what the page shows |

**If you only show a few columns,** you often need no objects at all: `select(Member.name, Book.title).join(...)` gives simple rows (lesson 28).

**`limit` and lists:** a list of 1,000,000 reviews is still a problem, even with one question. Fetch it in pages (lesson 44).

## What changed in the Smart Library

There is a new page, `GET /loans`. It shows the newest loans, with the name of the member and the title of the book. A test counts its questions: they must stay the same for 1 loan and for 4.

All relationships of the app now have `lazy="raise"`. If somebody forgets to load something, the test of that page fails at once.

## Remember

- Lazy loading in a loop means N+1 questions.
- One thing: `joinedload`. A list: `selectinload`.
- Never join two lists in one question.
- Count the questions in a test.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/sqlalchemy/doc/build/orm/queryguide/relationships.rst`, about lazy, joined and select IN loading, and `raiseload`
- The numbers came from real runs. A second run of [measure.py](measure.py) gave 210.1, 6.7, 122.9 and 24.0 ms.
- [test_lesson.py](test_lesson.py) checks the claims. You do not need to read it.
