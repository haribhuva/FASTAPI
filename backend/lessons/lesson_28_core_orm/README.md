# Lesson 28: Core, the ORM and the Session

After this lesson you can describe your tables as Python classes, and choose the right tool for each question.

## 1. The problem

So far, all our SQL is text inside Python. Python does not read that text. If you write `titel` instead of `title`, no editor warns you. You find the mistake when a visitor asks.

And each answer is a row of plain values. From it, you build a book by hand, change it by hand, and write the `UPDATE` by hand. In a large app, you write the same lines a hundred times.

## 2. First principles

A table and a class have a similar form:

| In the database | In Python |
|---|---|
| Table `books` | Class `Book` |
| Column `title` | Attribute `title` |
| One row | One object |

So a program can translate between them. Such a translator is called an **ORM**, an object-relational mapper. It turns rows into objects, and changes of objects into SQL.

SQLAlchemy has two layers:

- **Core** builds SQL from Python parts, and gives you **rows**.
- The **ORM** stands on top of Core, and gives you **objects**. It also remembers what you change.

```mermaid
flowchart TD
    A["Your code"] --> O["ORM: objects, Session"]
    A --> C["Core: select, insert, rows"]
    O --> C
    C --> E["Engine and pool"]
    E --> D[("Database")]
```

The most important part of the ORM is the **Session**. It borrows a connection, holds a transaction, and keeps a list of the objects that you work with.

**In the library:** Core brings you a typed list from the archive. The ORM brings the index cards themselves. The Session is your **desk**: you correct the cards there. At the end, somebody writes all corrections into the archive.

**Where this picture stops being accurate:** a card on your desk is a copy. The archive can change in the meantime, and your copy does not notice.

## 3. Make it work

[models.py](models.py) describes the tables:

```python
class Base(DeclarativeBase):
    """All our tables belong to this class."""


class Book(Base):
    __tablename__ = "books"
    __table_args__ = (CheckConstraint("copies >= 0"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    author: Mapped[str]
    copies: Mapped[int] = mapped_column(default=1)
```

- `__tablename__` is the name of the table.
- `Mapped[str]` means: a column with text. A missing value is not allowed. For a column that may be empty, write `Mapped[str | None]`.
- Unlike Pydantic, the class checks nothing when you make an object. The database refuses a missing value when you save.
- `mapped_column(...)` says more about a column, such as "this is the primary key".
- `__table_args__` holds rules for the whole table.

The file has a second class, `Loan`. Its column `book_id: Mapped[int] = mapped_column(ForeignKey("books.id"))` is the `REFERENCES` of lesson 26.

Such a class is called a **model**. Do not mix it up with a Pydantic model. Pydantic describes what comes in and goes out through the door. This one describes what stands on the shelves.

From [step1_works.py](step1_works.py), first Core:

```python
with engine.begin() as connection:
    new = {"title": "Dune", "author": "Frank Herbert"}
    connection.execute(insert(Book).values(new))
    question = select(Book.id, Book.title).where(Book.copies > 0)
    print(question)
    print(connection.execute(question).all())
```

`Book.copies > 0` is not calculated by Python. SQLAlchemy turns it into SQL. `all()` gives a list of all results.

If you write `Book.titel`, a good editor warns you, and Python stops at that line before any SQL is sent. **Careful:** `book.titel = "x"` on an *object* gives no error, and nothing is saved.

And now the ORM:

```python
with Session(engine) as session:
    session.add(Book(title="Emma", author="Jane Austen", copies=2))
    session.commit()

with Session(engine) as session:
    question = select(Book).where(Book.author == "Jane Austen")
    book = session.scalars(question).one()
    print(book.title, book.copies)
    book.copies = 3  # we only change the object
    session.commit()
```

- `session.add(...)` puts a new object on the desk. `commit()` saves it.
- `select(Book)` asks for whole books. `scalars` gives the first column of each row. For `select(Book)`, that is the object itself. `one()` takes exactly one. If there are none, or more than one, it raises an error.
- `book.copies = 3` changes only the object. At the latest at the `commit()`, the Session writes the `UPDATE` for us. (Lesson 30 shows when it writes earlier.)
- `session.get(Book, 2)` finds a book by its primary key, or gives `None`.

```bash
uv run python -m lessons.lesson_28_core_orm.step1_works
```

```text
CREATE TABLE books (
	id INTEGER NOT NULL, 
	title VARCHAR NOT NULL, 
	author VARCHAR NOT NULL, 
	copies INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	CHECK (copies >= 0)
)
--- Core: rows
SELECT books.id, books.title 
FROM books 
WHERE books.copies > :copies_1
[(1, 'Dune')]
--- ORM: objects
Emma 2
after the change: Emma 3
```

The table was made from the class, with `Base.metadata.create_all(engine)`. `metadata` is the collection of all tables of `Base`. `VARCHAR` is another word for text.

Look at `:copies_1`. SQLAlchemy sends the 0 separately, as you learned in lesson 25. It does so for all SQL that is built from these parts. In `text(...)`, you must still write `:name` yourself.

(`default=1` does not appear in the table. SQLAlchemy fills this value in itself, when it adds a row. Another program that adds a book must name the copies.)

## 4. Make it break

[step2_breaks.py](step2_breaks.py) makes two mistakes that you will see in many projects:

```bash
uv run python -m lessons.lesson_28_core_orm.step2_breaks
```

```text
1. objects for a question about numbers
   200000 copies, 2.23 s
2. one session for all visitors
   Asha: FOREIGN KEY constraint failed
   Ravi: This Session's transaction has been rolled back due to a previous exception during flush
```

**1. Objects for a number.** We wanted to know how many copies the library has:

```python
return sum(book.copies for book in session.scalars(select(Book)))
```

This brings 100,000 books to Python, makes an object from each, adds up one number, and throws all of them away.

**2. One Session for everybody.** Asha asks for a book that does not exist, and gets an error. That is right. But then Ravi asks a harmless question, and gets an error **because of Asha**. If a Session fails while it saves its
objects, it refuses all work until somebody calls `rollback()`. ("During flush" means: while it sent its changes to the database. Lesson 30 explains this word.)

There is a worse danger. A Session is **not made for several threads at once**. Two visitors on one desk mix up their cards: one of them commits the half-finished changes of the other.

## 5. Make it right

From [step3_better.py](step3_better.py). First, let the database do the calculation:

```python
def count_copies(session: Session) -> int:
    return session.scalars(select(func.sum(Book.copies))).one()
```

`func.sum` is SQL's own `sum`. `func` gives you every function of the database, such as `func.count`.

Second, each job gets its **own** Session:

```python
new_session = sessionmaker(engine)


def lend(new_session: sessionmaker[Session], book_id: int, member: str) -> None:
    with new_session.begin() as session:
        session.add(Loan(book_id=book_id, member=member))
```

- `sessionmaker(engine)` makes a small factory. Each call gives a fresh Session. Like the engine, there is **one** factory for the whole app.
- `new_session()` in a `with` closes the Session at the end. You commit yourself.
- `new_session.begin()` also commits at the end, or takes everything back after an error. You know this from `engine.begin()`.

```bash
uv run python -m lessons.lesson_28_core_orm.step3_better
```

```text
copies: 200000
Asha has no book: FOREIGN KEY constraint failed
Ravi has the book
```

**Why it works:** Asha's error ends together with Asha's Session. Ravi gets a new one. A Session costs very little, because the connection comes from the pool.

The rule: **one Session for one job**. In a web app, one job is one request. Lesson 31 builds exactly that.

## 6. Make it fast

```bash
uv run python -m lessons.lesson_28_core_orm.measure
```

How many copies do 100,000 books have? On our computer (6 cores, 14 GB of memory, Python 3.14.4):

| Way | Time | Memory in Python |
|---|---|---|
| Objects: `select(Book)`, then add up | 2,275.7 ms | 129.40 MB |
| Rows: `select(Book.id, ...)`, then add up | 522.6 ms | 31.61 MB |
| The database adds up: `func.sum` | 28.4 ms | 0.01 MB |

An object can do more than a row, and so it costs more: here about four times as much. But the largest difference is the last line. **Do not fetch what you do not need.**

For one book, or for twenty, you will not notice the difference between objects and rows.

## 7. Trade-offs

| Tool | Good for | Not good for |
|---|---|---|
| ORM objects | Finding a few things, changing them, saving them | Reports, and thousands of rows |
| Rows: `select(Book.id, Book.title)` | Lists that are only shown | Things that you want to change |
| `func.sum`, `func.count`, `GROUP BY` | Numbers about many rows | |
| `text("...")` | A special command that you cannot build otherwise | Everyday questions |

You do not have to decide once for the whole app. All of them work in the same Session: `session.execute(select(Book.id, Book.title))` gives rows.

**What the ORM costs:** it hides the SQL. You can write one harmless line, and it sends a hundred questions. Lesson 33 shows this. So look at the SQL again and again, with `engine.echo = True`. The ORM saves you typing. It does not save you from knowing SQL.

## What changed in the Smart Library

Nothing yet. The next two lessons explain what the Session remembers, and when it writes. Then we build it in.

## Remember

- A model class describes a table. An object is a row.
- Core gives rows. The ORM gives objects, and saves their changes.
- One engine and one `sessionmaker` for the app. One Session for each job.
- Let the database count and add up.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/sqlalchemy/doc/build/tutorial/metadata.rst`, about models
- `reference/sqlalchemy/doc/build/orm/session_basics.rst`, about the Session, `sessionmaker`, and why a Session is not shared between threads
- `reference/sqlalchemy/doc/build/tutorial/data_select.rst`, about `select`
- The numbers came from real runs of [measure.py](measure.py). `tracemalloc` measured the memory. It sees only Python's own memory, and not that of SQLite.
- [test_lesson.py](test_lesson.py) checks the claims. You do not need to read it.
