# Lesson 34: Bulk changes and stale objects

After this lesson you can change thousands of rows with one command, and keep the objects in your Session correct.

## 1. The problem

Every book by Jane Austen gets one more copy. There are 10,000 of them. Your program reads 10,000 books, adds one to each, and writes 10,000 books back. That is slow, and quite unnecessary. In SQL, it is one line.

So you send that one line. Now the **table** is right. But your Session still holds some of these books as objects. Do they know about it? If not, the next save may destroy your work.

## 2. First principles

You know two ways to change data:

- **Through objects:** `book.copies += 1`. The Session sees the change, and writes it later.
- **Directly in the table:** one `UPDATE` for many rows. The database does the work, and no object is needed. This is called a **bulk change**.

The second way passes the desk by. An object on the desk can now hold an old value. It is **stale**.

```mermaid
flowchart LR
    U["one UPDATE"] --> D[("Table: 10")]
    U -.->|"who tells the desk?"| O["Object: 1"]
```

**In the library:** the archivist stamps a new number on 10,000 cards in the archive. The three cards on your desk are not in the archive now. Somebody has to tell you.

**Where this picture stops being accurate:** the cards on your desk are copies. The original in the archive is stamped too. So for a while, there are two cards with different numbers.

## 3. Make it work

From [step1_works.py](step1_works.py):

```python
by_austen = Book.author == "Jane Austen"
more = update(Book).where(by_austen).values(copies=Book.copies + 1)
print("changed:", session.execute(more).rowcount)

empty = delete(Book).where(Book.id > 900)
print("deleted:", session.execute(empty).rowcount)
session.commit()
```

- `update` and `delete` come from `sqlalchemy`.
- `values(copies=Book.copies + 1)`: the **database** calculates this, for each row.
- `rowcount` is the number of changed rows.
- Without `.where(...)`, it changes **every** row.

```bash
uv run python -m lessons.lesson_34_bulk.step1_works
```

```text
changed: 500
deleted: 100
   UPDATE books SET copies=(books.copies + ?) WHERE books.author = ?
   DELETE FROM books WHERE books.id > ?
```

Two commands, for 600 changes.

## 4. Make it break

From [step2_breaks.py](step2_breaks.py):

```python
book = session.get_one(Book, 1)
all_ten = update(Book).values(copies=10)
session.execute(all_ten, execution_options={"synchronize_session": False})
...
book.copies += 1  # The mistake: this uses the old number.
session.commit()
```

`execution_options` gives SQLAlchemy extra instructions for this one command. In lesson 29, you wrote it as a method. `synchronize_session=False` means: "do not tell the desk". You will find it in many old examples on the internet.

```bash
uv run python -m lessons.lesson_34_bulk.step2_breaks
```

```text
in the table: 10
in our object: 1
after 'one more': 2
```

The table says 10, and the object still says 1. One more is 2. The Session writes the 2 into the table. So nine copies have disappeared. **There was no error.**

## 5. Make it right

`synchronize_session` says how the desk is told:

| Mode | How it finds the objects |
|---|---|
| `"evaluate"` | Python checks the condition for each object on the desk |
| `"fetch"` | The database reports which rows it has changed, with `RETURNING` |
| `"auto"`, the **default** | Tries `evaluate`. If Python cannot check the condition, it takes `fetch` |
| `False` | Nobody is told. You must do it yourself |

[step3_better.py](step3_better.py) does the same work in all four modes:

```bash
uv run python -m lessons.lesson_34_bulk.step3_better
```

```text
auto       after 'one more': 11
      UPDATE books SET copies=? WHERE books.copies < ?
      UPDATE books SET copies=? WHERE books.id = ?
evaluate   after 'one more': 11
      UPDATE books SET copies=? WHERE books.copies < ?
      UPDATE books SET copies=? WHERE books.id = ?
fetch      after 'one more': 11
      UPDATE books SET copies=? WHERE books.copies < ? RETURNING id
      UPDATE books SET copies=? WHERE books.id = ?
False      after 'one more': 11
      UPDATE books SET copies=? WHERE books.copies < ?
      SELECT books.id, books.title, books.author, books.copies FROM books WHERE b
      UPDATE books SET copies=? WHERE books.id = ?
```

All four end with 11. In the last one, we helped ourselves: `session.expire_all()` marks all objects as old. So the book was read again, and that is the extra `SELECT`.

(The script leaves out the first and the last `SELECT`, which are the same in all modes. It also cuts long lines.)

`RETURNING id` at the end of an `UPDATE` makes the database answer with the numbers of the changed rows.

**So: leave the default alone.** Then this mistake does not happen, as long as the objects were right before the change.

### The trap: objects that were old already

Python checks the condition with the values **on the desk**. If these are old already, it can be wrong. Our test shows it:

1. We read book 2. It has 1 copy.
2. Another visitor sets it to 50.
3. We send: "every book with more than 10 copies gets 7".

The database changes book 2. But Python looks at our old object, sees 1 copy, and thinks: "this one does not fit". The object stays at 1. The table says 7. The default has this trap too, because `"auto"` tries `evaluate` first.

With `"fetch"`, the database itself says which rows it has changed. So our object gets the 7. But `"fetch"` finds only the **rows**. With `copies=Book.copies + 1`, Python still calculates the new value from the old object. If the object says 1 and the table says 50, we end with 2 in the object and 51 in the table. Our test shows this for all three modes.

So if others may have changed the same rows, no mode is enough. Call `session.expire_all()` after the change, or use a fresh Session.

## 6. Make it fast

```bash
uv run python -m lessons.lesson_34_bulk.measure
```

One more copy for 10,000 of 20,000 books, on our computer (6 cores, 14 GB of memory, Python 3.14.4):

| Way | Time |
|---|---|
| Read 10,000 objects, change them, save them | 759.0 ms |
| One `UPDATE`, with an empty desk | 18.0 ms |

About 42 times faster. And what do the modes cost, if there are 20,000 objects on the desk?

| Mode | Time |
|---|---|
| `"evaluate"` | 747.9 ms |
| `"fetch"` | 512.9 ms |
| `False` | 166.1 ms |

With so many objects, keeping the desk right costs more than the change itself. But the answer is not `False`. The answer is: **do not have 20,000 objects on the desk** when you make a bulk change. Give it a Session of its own. With an empty desk, there is nobody to tell.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| A bulk change | It passes your Python code by. A rule that stands only there is not checked | If each row needs a decision in Python |
| Objects | Slow for many rows | For more than some hundred rows with the same change |
| `synchronize_session=False` | You are responsible for the old objects | Unless the Session is used for nothing else |

**Bulk deletes and cascades:** `delete(Book)` does not look at the `cascade` of your relationships. Only the rules in the table count, such as `ON DELETE CASCADE`. That is one more reason to put them there, as in lesson 32.

## What changed in the Smart Library

Nothing. The app changes only single rows at present. But the form `UPDATE ... SET copies = copies - 1 WHERE copies > 0` will return in lesson 39, to save the last copy.

## Remember

- The same change for many rows: one `update`, and no objects.
- After a bulk change, objects can be stale.
- Leave `synchronize_session` at its default. If others may change the same rows, call `expire_all()` after the change.
- Best of all: a bulk change in a fresh Session.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/sqlalchemy/doc/build/orm/queryguide/dml.rst`, about bulk changes and `synchronize_session`
- `reference/sqlalchemy/lib/sqlalchemy/orm/bulk_persistence.py`, about `"auto"`. The documentation says that `"auto"` uses `"fetch"` with a database such as SQLite. But the code tries `"evaluate"` first, and our runs show the same. We describe what really happens in version 2.1.10.
- The numbers came from real runs. A second run of [measure.py](measure.py) gave 762.7 and 17.7 ms, and then 773.2, 549.1 and 169.1 ms.
- [test_lesson.py](test_lesson.py) checks the claims, including the trap. You do not need to read it.
