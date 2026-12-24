# Lesson 25: Tables, keys and plain SQL

After this lesson you can store books in a database, find them again, and let the database refuse bad facts.

## 1. The problem

Our library keeps its books in a Python dictionary. Stop the program, and every new book is gone.

"Then I write them into a JSON file," you may say. That works for ten books. With 100,000 books, you must write the **whole file** again to change one number. And if the program crashes halfway, half a file is
left. Then you have lost all books, and not only one.

## 2. First principles

What do we need from a place for facts?

1. The facts stay when the program stops.
2. We can change **one** fact without touching the others.
3. We can find a fact without knowing where it lies.
4. Wrong facts are refused.

A **database** is a program that does this. We use a **relational** database, which keeps facts in **tables**:

| id | title | author | copies |
|---|---|---|---|
| 1 | Emma | Jane Austen | 2 |
| 2 | Dune | Frank Herbert | 1 |

- A **row** is one thing: here, one book.
- A **column** is one kind of fact, such as the title. Each column has a name and a type.
- The **primary key** is the column that names a row. It is different for each row, and it should never change. Here it is `id`.

Why not use the title as the key? Two books may have the same title, and a title may be corrected. A number without a meaning never has to change.

We speak to the database in **SQL**. In Python, you say **how** to find something: go through the list, compare, collect. In SQL, you say only **what** you want. The database chooses the way.

**In the library:** the database is the shelves, together with a strict keeper. You hand the keeper a note, and never go to the shelves yourself.

**Where this picture stops being accurate:** a book stands in only one place. A database hands out copies of its facts, and a hundred readers can have the same one.

We use **SQLite**. It is a small database that keeps everything in one file, and Python already contains it. There is nothing to install. From lesson 36 on, we use PostgreSQL, a larger one with a server of its own. The ideas and most
of the SQL are the same there. A few details differ, such as the automatic numbers and the `?`.

## 3. Make it work

From [step1_works.py](step1_works.py):

```python
MAKE_TABLE = """
CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY,
    title TEXT,
    author TEXT,
    copies INTEGER
)
"""
```

Three quotation marks begin a text with several lines. Inside is SQL: make a table called `books`, if there is none yet, with these four columns. `TEXT` and `INTEGER` are the types. SQL words are often written in capital
letters, but they do not have to be.

```python
def add_book(db: sqlite3.Connection, title: str, author: str, copies: int) -> int:
    cursor = db.execute(
        "INSERT INTO books (title, author, copies) VALUES (?, ?, ?)",
        (title, author, copies),
    )
    db.commit()
    return cursor.lastrowid
```

- `db` is a **connection**: our open line to the database.
- `execute` runs a command. It gives back a **cursor**, the object that holds the result.
- `INSERT INTO` adds a row. We give no `id`. SQLite chooses a free number, and `lastrowid` tells us which one.
- Each `?` keeps a place free. The values follow separately, in the same order.
- `commit()` means: "this is final, keep it". **Without it, the new row is lost** when the program ends.

```python
def find_book(db: sqlite3.Connection, book_id: int) -> tuple | None:
    question = "SELECT id, title, author, copies FROM books WHERE id = ?"
    return db.execute(question, (book_id,)).fetchone()
```

`SELECT` names the columns, `FROM` the table, and `WHERE` says which rows. `fetchone()` gives one row as a tuple, or `None`. `fetchall()` gives a list of all rows. The comma in `(book_id,)` makes a tuple with one value.

```bash
uv run python lessons/lesson_25_sql/step1_works.py
```

```text
added: (1, 'Emma', 'Jane Austen', 2)
changed: (1, 'Emma', 'Jane Austen', 5)
all books:
  (1, 'Emma', 5)
```

**Run it a second time.** Now there are two books. The first one was still there. The file is `practice/library.db`. If you want to start again, delete it.

(`closing(...)` comes from `contextlib`. It closes the connection at the end of the `with` block, even after an error.)

### The words you need most

Here `*` means "all": `SELECT *` gives all columns, and `count(*)` counts all rows.

| You want to | SQL |
|---|---|
| Add | `INSERT INTO books (title) VALUES (?)` |
| Find | `SELECT title FROM books WHERE copies > 2` |
| Put in order | `SELECT title FROM books ORDER BY title` |
| Take only the first ten | `SELECT title FROM books ORDER BY title LIMIT 10` |
| Count | `SELECT count(*) FROM books` |
| Change | `UPDATE books SET copies = 5 WHERE id = 1` |
| Remove | `DELETE FROM books WHERE id = 1` |

Two traps:

- **Without `WHERE`, `UPDATE` and `DELETE` change every row.** Write the `WHERE` first.
- **Without `ORDER BY`, the rows have no promised order**, even if it looks right today.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) shows three ways to lose or spoil your books:

```bash
uv run python -m lessons.lesson_25_sql.step2_breaks
```

```text
1. a crash while saving a JSON file
   readable before: True
   readable after:  False
2. a table without rules
   (1, 'Emma', 'Jane Austen', 2)
   (2, 'Emma', 'Jane Austen', 2)
   (3, None, 'Nobody', -5)
   (4, 'Dune', 'Frank Herbert', 'many')
3. a visitor's words inside the command
   a normal title: near "s": syntax error
   a strange title finds 4 books
```

**1. The JSON file.** A program was saving 100,000 books, and we killed it. Half a file is left, and Python cannot read it.

**2. A table without rules.** The first table accepts everything: the same book twice, a book without a title, minus five copies, and even "many" copies. By default, SQLite treats a type only as a wish. "But Pydantic checks the data!" Yes, at
the door of the API. But one day somebody writes an import script, and it does not go through that door.

**3. Glued text.** This function puts the visitor's words into the command:

```python
def find_by_title_badly(db: sqlite3.Connection, title: str) -> list[tuple]:
    # The mistake: the visitor's words become part of the command.
    return db.execute(f"SELECT id, title FROM books WHERE title = '{title}'").fetchall()
```

In SQL, a text stands between two `'`. The title `The Handmaid's Tale` contains one, so the text ends too early. A normal visitor gets an error.

An attacker uses this. They search for `x' OR 'a' = 'a`, and the command becomes:

```sql
SELECT id, title FROM books WHERE title = 'x' OR 'a' = 'a'
```

`'a' = 'a'` is always true, so they get **all** rows. In a table of members, that would be everybody's data. This attack is called **SQL injection**. Lesson 63 returns to it.

## 5. Make it right

### Rules inside the table

From [step3_better.py](step3_better.py):

```sql
CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY,
    isbn TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL CHECK (title <> ''),
    author TEXT NOT NULL,
    copies INTEGER NOT NULL DEFAULT 1 CHECK (copies >= 0)
) STRICT
```

| Rule | It means |
|---|---|
| `NOT NULL` | This fact must not be missing |
| `UNIQUE` | No two rows may have the same value |
| `CHECK (...)` | This must not be false. `<>` means "is not equal to" |
| `DEFAULT 1` | If nobody gives a value, take this one |
| `STRICT` | The types are a rule, and not a wish. This word belongs to SQLite. PostgreSQL is always strict. `'5'` is still changed into the number 5, but `'many'` is refused |

Such a rule is called a **constraint**. It holds for **every** program that uses the table.

The **ISBN** is the number that is printed on a real book. It is `UNIQUE`, so nobody can add the same book twice. But it is not our primary key: a wrongly typed ISBN must be corrected, and a key should never change.

(Very old books have no ISBN, and this table refuses them. To allow them, leave out `NOT NULL` there. `UNIQUE` still permits many rows without a value.)

`NULL` is SQL's word for "no value", like `None`. It is strange: `WHERE title = NULL` never finds anything. Write `WHERE title IS NULL`.

### Never glue

```python
question = "SELECT id, title, author, copies FROM books WHERE title = ? ORDER BY id"
return db.execute(question, (title,)).fetchall()
```

**Why it works:** the command and the value travel separately. SQLite reads the command first. After that, the value can only be a value. It can never become a command, whatever stands in it.

### Save, or change nothing

```python
def change_copies(db: sqlite3.Connection, book_id: int, copies: int) -> bool:
    """Return False if there is no such book."""
    with db:
        cursor = db.execute(
            "UPDATE books SET copies = ? WHERE id = ?", (copies, book_id)
        )
    return cursor.rowcount == 1
```

- `with db:` calls `commit()` at the end. After an error, it takes back everything since the last commit instead. That is called a **rollback**. **Careful:** it does not close the connection.
- `rowcount` is the number of changed rows. An `UPDATE` for a missing book is **not an error**. It changes 0 rows, and says nothing. So look.

`db.row_factory = sqlite3.Row` makes each row easier to use. Then you can write `row["title"]`, and not only `row[1]`. To print a row, write `print(dict(row))`.

```bash
uv run python lessons/lesson_25_sql/step3_better.py
```

```text
refused: UNIQUE constraint failed: books.isbn
refused: NOT NULL constraint failed: books.title
refused: CHECK constraint failed: copies >= 0
refused: cannot store TEXT value in INTEGER column books.copies
"The Handmaid's Tale": [{'id': 2, 'title': "The Handmaid's Tale", 'author': 'Margaret Atwood', 'copies': 1}]
"x' OR 'a' = 'a": []
book 1 changed: True
book 99 changed: False
```

All four bad books are refused. Python raises `sqlite3.IntegrityError` when a constraint refuses a row. The strange title is now only a title that no book has.

**And a crash?** Our test kills a program that has just changed 100,000 rows, before its commit. Afterwards, all 100,000 rows are there, with their **old** values. Before SQLite changes the file, it notes the old content in a second file. After
a crash, it uses that note to go back. Lessons 27 and 38 explain more.

## 6. Make it fast

```bash
uv run python -m lessons.lesson_25_sql.measure
```

With 100,000 books, on our computer (6 cores, 14 GB of memory, Python 3.14.4):

| Work | JSON file | Table |
|---|---|---|
| Change one book | 837.8 ms | 11.3 ms |

The table is about 70 times faster, and it does **more**. At each commit, SQLite waits until the disk has really stored the change. Our JSON program does not wait for that.

| Find one book in the table | Time | What SQLite says about its way |
|---|---|---|
| By `id` | 0.057 ms | `SEARCH books USING INTEGER PRIMARY KEY (rowid=?)` |
| By `title` | 26.5 ms | `SCAN books` |

In SQLite, the rows of this table are kept in the order of their `id`. So SQLite goes almost directly to number 77,777. For a title, it must read **all** rows. That is a `SCAN`. Both answers are correct, but one takes about 460 times
longer. Lesson 41 shows how an **index** helps.

You can ask for the way yourself. Write `EXPLAIN QUERY PLAN` in front of a `SELECT`:

```python
plan = db.execute("EXPLAIN QUERY PLAN SELECT * FROM books WHERE title = 'Emma'")
print(plan.fetchone()["detail"])
```

This needs the `row_factory` of step 3.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| A database | You must learn SQL, and plan your tables | For a few settings, or for data that you can make again |
| Rules in the table | A rule is harder to change later | For rules that change every month. Keep those in Python |
| SQLite | Only **one** program can write at a time | When many servers must write to the same data |
| A number as the key | It says nothing about the book | Seldom. Add `UNIQUE` for the real-life number |

**Check in both places.** Pydantic gives the visitor a friendly message. The table is the last guard.

**One surprise:** if you delete the book with the highest `id`, SQLite may give the same number to the next new book. An old link would then show another book. `INTEGER PRIMARY KEY AUTOINCREMENT` prevents this, with
a little more work for each new row.

## What changed in the Smart Library

Nothing yet. Its books still live in a dictionary. First we need relationships between tables, and a good way to share connections. In lesson 31, the database moves into the API.

## Remember

- A table has rows and columns. The primary key names a row, and never changes.
- SQL says what you want, and not how to get it.
- Values go through `?`, always.
- Without `commit`, a change is lost when the connection closes.
- Without `WHERE`, a change hits every row.
- Let the table refuse what must never be true.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- Python's documentation of [sqlite3](https://docs.python.org/3.14/library/sqlite3.html), about placeholders, `commit` and `with`
- SQLite's documentation about [STRICT tables](https://www.sqlite.org/stricttables.html), [AUTOINCREMENT](https://www.sqlite.org/autoinc.html) and [when to use SQLite](https://www.sqlite.org/whentouse.html)
- We used SQLite 3.46.1, which came with our Python.
- The numbers came from real runs. A second run of [measure.py](measure.py) gave 854.2, 11.2, 0.056 and 26.5 ms.
- [test_lesson.py](test_lesson.py) checks the claims, including both crashes. You do not need to read it.
