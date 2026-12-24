# Lesson 26: Relationships, joins and normalisation

After this lesson you can plan tables in which every fact stands in only one place, and ask questions across several tables.

## 1. The problem

The library writes its loans into one long list:

| Loan | Title | Member | Email | Due |
|---|---|---|---|---|
| 1 | Dune | Asha | asha@example.com | 2026-03-10 |
| 2 | Emma | Asha | asha@example.com | 2026-03-12 |
| 3 | Emma | Ravi | ravi@example.com | 2026-03-15 |

It looks practical. Then Asha gets a new email address. It must be changed in every one of her loans. Somebody forgets one, and now the library knows two addresses. Which one is right? Nobody can say.

## 2. First principles

The list mixes facts about three different **things**: a book, a member and a loan. Asha's address is a fact about **Asha**, and not about a loan.

So here is the rule: **each kind of thing gets its own table, and each fact stands in one place.** Planning tables in this way is called **normalisation**.

In this lesson, a loan is a book that somebody has **now**. When the book comes back, we delete the loan. (To keep the history, you would leave the row and add a column `returned`.)

But a loan must still know its book and its member. It does not copy their facts. It keeps only their **number**:

```mermaid
erDiagram
    MEMBERS ||--o{ LOANS : "has"
    BOOKS ||--o{ LOANS : "is in"
    MEMBERS {
        int id
        text name
        text email
    }
    LOANS {
        int id
        int book_id
        int member_id
        text due
    }
    BOOKS {
        int id
        text title
    }
```

(In the picture, the side with two small lines means "exactly one". The side with the circle and the small fork means "none, one or many".)

A column that holds the primary key of another table is a **foreign key**. Here, `book_id` and `member_id` are foreign keys.

There are two kinds of relationships that you will meet every day:

- **One to many:** one member has many loans. The foreign key stands on the side of the **many**, in `loans`.
- **Many to many:** a member borrows many books, and a book is borrowed by many members. This needs a table **in between**. Here, it is `loans`.

**In the library:** the loan card shows only the number of the book and the number of the member. Whoever wants the address looks at the member's own card.

**Where this picture stops being accurate:** a paper card can show a number that does not exist. A database can refuse that.

## 3. Make it work

From [step1_works.py](step1_works.py):

```sql
CREATE TABLE loans (
    id INTEGER PRIMARY KEY,
    book_id INTEGER NOT NULL REFERENCES books (id),
    member_id INTEGER NOT NULL REFERENCES members (id),
    due TEXT NOT NULL
) STRICT;
```

`REFERENCES books (id)` makes the column a foreign key. It means: "this number must exist as an `id` in `books`".

The facts now stand in three tables. A **join** puts them together for one question:

```sql
SELECT members.name, books.title, loans.due
FROM loans
JOIN members ON members.id = loans.member_id
JOIN books ON books.id = loans.book_id
ORDER BY loans.id
```

Read it like this: start with the loans. For each loan, add the member whose `id` equals its `member_id`. Then add the book in the same way. Two tables may both have an `id`, so we write the name of the table in front, with a dot.

```bash
uv run python -m lessons.lesson_26_relationships.step1_works
```

```text
{'name': 'Asha', 'title': 'Dune', 'due': '2026-03-10'}
{'name': 'Asha', 'title': 'Emma', 'due': '2026-03-12'}
{'name': 'Ravi', 'title': 'Emma', 'due': '2026-03-15'}
```

This is the long list from the beginning. But now it is only an **answer**, and not the place where the facts are kept.

(In the file, `INSERT INTO books VALUES (1, 'Dune'), (2, 'Emma')` names no columns. Then you must give a value for each column, in order. Commas separate several rows. `executescript` runs several commands, with a `;` between them. A date is kept as text, because SQLite has no type for dates. Written as year-month-day, it can still be put in order.)

## 4. Make it break

```bash
uv run python -m lessons.lesson_26_relationships.step2_breaks
```

```text
1. Asha has a new address, and we change it in one loan
   her addresses: ['asha@new.example', 'asha@example.com']
2. Ravi brings his only book back, and we delete the loan
   what we know about Ravi: []
3. SQLite does not check references, unless we ask
   lent book: 999
   books: []
```

The first two mistakes come from the wide table:

1. **Two truths.** One address was changed, and the other was not.
2. **A lost member.** We only wanted to remove a loan. But the loan was the only place that knew Ravi. In the same way, somebody who has never borrowed a book cannot be in the list at all.

The third comes from SQLite. The table says `REFERENCES`, and still accepts book 999, which does not exist. For historical reasons, SQLite checks this only if you ask for it, **in each new connection**. Do it directly after `connect`. In the middle of a transaction, it does nothing, and gives no error:

```python
db.execute("PRAGMA foreign_keys = ON")
```

`PRAGMA` is SQLite's word for a setting. Other databases, such as PostgreSQL, always check. (`DISTINCT` in the file shows equal answers only once.)

## 5. Make it right

[step3_better.py](step3_better.py) uses the three tables, with the check switched on. It also adds reviews:

```sql
CREATE TABLE reviews (
    book_id INTEGER NOT NULL REFERENCES books (id) ON DELETE CASCADE,
    member_id INTEGER NOT NULL REFERENCES members (id),
    stars INTEGER NOT NULL CHECK (stars BETWEEN 1 AND 5),
    PRIMARY KEY (book_id, member_id)
) STRICT
```

Our third book is called *Kim*. Nobody has borrowed it.

`BETWEEN 1 AND 5` means from 1 to 5, both included.

**A key of two columns.** `PRIMARY KEY (book_id, member_id)` means: the **pair** is different in each row. Asha may review many books, and Kim may have many reviews. But Asha can review Kim only once.

**What happens to the reviews when a book is deleted?** You decide it in the table:

| In the table | When the book is deleted |
|---|---|
| Nothing special | It is refused while a row points at the book |
| `ON DELETE CASCADE` | The rows that point at it are deleted too |
| `ON DELETE SET NULL` | They stay, but point at nothing. The column must allow `NULL` |

In SQLite, all three work only when the check is switched on.

A review without its book is useless, so it may go too. A loan is different: somebody still has that book at home. So the database should refuse.

```bash
uv run python -m lessons.lesson_26_relationships.step3_better
```

```text
lend a missing book: refused, FOREIGN KEY constraint failed
delete a lent book: refused, FOREIGN KEY constraint failed
review Kim: done
review Kim again: refused, UNIQUE constraint failed: reviews.book_id, reviews.member_id
{'title': 'Dune', 'loans': 1}
{'title': 'Emma', 'loans': 2}
{'title': 'Kim', 'loans': 0}
delete Kim: done
reviews left: 0
```

(A primary key is always unique, so SQLite says `UNIQUE` in the message about the second review.)

The address is changed once now, in one row of `members`. There is no second place that could be forgotten.

### Counting, and the rows that disappear

How many loans does each book have now?

```sql
SELECT books.title, count(loans.id) AS loans
FROM books
LEFT JOIN loans ON loans.book_id = books.id
GROUP BY books.id
ORDER BY books.id
```

- `GROUP BY books.id` makes one group for each book. `count` then counts inside each group.
- `AS loans` gives the column a name in the answer.
- A normal `JOIN` shows only books **with** a loan. Kim would disappear from the list. A `LEFT JOIN` keeps every row of the first table. Where nothing fits, the columns of the second table are `NULL`.
- `count(loans.id)` does not count `NULL`, so Kim gets 0. `count(*)` counts rows, and Kim would get 1. That is a well-known trap.

## 6. Make it fast

```bash
uv run python -m lessons.lesson_26_relationships.measure
```

With 100,000 loans, 1,000 members and 5,000 books, on our computer (6 cores, 14 GB of memory, Python 3.14.4):

| | One wide table | Three tables |
|---|---|---|
| Size of the file | 11.1 MB | 2.9 MB |
| Change one member's address | 59.2 ms, 100 rows | 11.6 ms, 1 row |
| Read 50 loans with names and titles | 0.180 ms | 0.196 ms |
| Read all loans with names and titles | 324.0 ms | 350.8 ms |

The three tables are smaller, and quicker to change. The wide table must read all rows to find
the name. The small one finds member 7 by the key, and then mostly waits for the disk. **Reading is a little slower**, about 8 to 11% for all loans, because the database must look up each member and each book. It finds them by their primary key, so it is quick.

That is a good price for having only one truth.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| Normalised tables | Questions need joins | For a report that is made once, and never changed |
| Foreign keys | Each new row is checked. Deleting a book must also search the loans (lesson 41 makes that quick) | Hardly ever |
| `ON DELETE CASCADE` | One small command can delete a great deal | For anything that somebody may still need, such as loans or bills |

**Some copies are correct.** A bill shows the price **on the day of the sale**. If the price changes later, the bill must not change. This is no duplicate. It is another fact: "what the member paid". Ask yourself: if the first value changes,
should this one change too? If yes, do not copy it.

Sometimes a copy is made on purpose, to read faster. This is called **denormalisation**. First measure that you need it. Then you must keep both places equal, for ever.

## What changed in the Smart Library

Nothing in the code yet. But we have its plan now: `books`, `members`, `loans` and `reviews`. Lesson 31 puts it into the app.

## Remember

- One table for each kind of thing. Each fact in one place.
- The foreign key stands on the side of the many. Many to many needs a table in between.
- `JOIN` drops what has no partner. `LEFT JOIN` keeps it.
- In SQLite, switch the check of foreign keys on in each connection.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- SQLite's documentation about [foreign keys](https://www.sqlite.org/foreignkeys.html), and its [types](https://www.sqlite.org/datatype3.html)
- The outputs and numbers came from real runs. A second run of [measure.py](measure.py) gave 59.2 and 13.4 ms for the change, 0.176 and 0.196 ms for 50 loans, and 326.6 and 361.7 ms for all loans.
- [test_lesson.py](test_lesson.py) checks the claims. You do not need to read it.
