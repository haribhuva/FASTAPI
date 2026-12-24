# Lesson 44: Offset vs keyset pagination

After this lesson, page 5,000 of a list is as quick as page 1.

> All numbers come from real runs with PostgreSQL 16.16, installed directly on a computer, without Docker.

## 1. The problem

The library shows its books, 20 on each page. Page 1 is quick. Then a search engine visits every page, one after the other. Page 5,000 is slow, and page 10,000 is worse.

A member reports something else: "Book 3 was at the end of page 1, and at the beginning of page 2 again. And yesterday, one book was missing."

## 2. First principles

A long list is shown in pieces. This is called **pagination**. How do you say which piece you want? There are two ways:

- **"Skip 100,000 books, and give me 20."** SQL calls this `OFFSET`.
- **"Give me the 20 books after this one."** This is **keyset pagination**. The place where you stopped is called a **cursor**, like a bookmark.

**In the library:** a visitor says "go on reading at line 100,001". You must count all lines from the beginning. Another visitor says "go on after the bookmark". You open the book there at once.

And if somebody puts in a new page at the front? Then line 100,001 is another line now. The bookmark is still in the right place.

**Where this picture stops being accurate:** our bookmark is not an object in the book. It is the value of the last row, such as "Book 000024, number 99". It works even if this row has been deleted.

## 3. Make it work

From [step1_works.py](step1_works.py), the way with `OFFSET`:

```python
question = (
    select(Book.id, Book.title)
    .order_by(Book.title, Book.id)
    .offset((number - 1) * size)
    .limit(size)
)
```

Look at `order_by(Book.title, Book.id)`. Four books in our table have the same title. If we sorted by the title only, their order would be a matter of luck, and could change from page to page. **So the order must always end with something unique.**

```bash
uv run python -m lessons.lesson_44_pagination.step1_works
```

```text
page 1: [(1, 'Book 000000'), (2, 'Book 000000'), (3, 'Book 000000')]
page 2: [(4, 'Book 000001'), (5, 'Book 000001'), (6, 'Book 000001')]
```

## 4. Make it break

[step2_breaks.py](step2_breaks.py) asks for a page at the beginning, and for one deep inside 200,000 books. Then it reads page 1, a colleague adds a book, and it reads page 2.

```bash
uv run python -m lessons.lesson_44_pagination.step2_breaks
```

```text
OFFSET 0:
   ->  Index Only Scan using   time=0.055..0.069 rows=20 loops=1
   Execution Time: 0.107 ms
OFFSET 100000:
   ->  Index Only Scan using   time=0.041..78.247 rows=100020 loops=1
   Execution Time: 90.438 ms
page 1 and page 2: [1, 2, 3] [3, 4, 5]
```

1. **`rows=100020`**. To show 20 books, PostgreSQL read 100,020, and threw 100,000 away. We have the best index for this order, and it did not help. Counting is counting.
2. **Book 3 comes twice.** The new book pushed everybody one place further. If a book had been deleted, one would be **missing**, and nobody would notice.

## 5. Make it right

From [step3_better.py](step3_better.py):

```python
question = select(Book.id, Book.title).order_by(Book.title, Book.id)
if cursor is not None:
    place = read_cursor(cursor)
    question = question.where(tuple_(Book.title, Book.id) > place)
found = session.execute(question.limit(size + 1)).all()
```

`tuple_(Book.title, Book.id) > place` compares **pairs**. It means: "a later title, or the same title and a larger number". With `Book.title > title` alone, we would jump over the other books with the same title.

With the index `(title, id)`, PostgreSQL goes directly to this place, and reads on from there.

**Is there a next page?** We ask for one book more than we show. If it comes, there is more. We do not have to count anything.

**The cursor travels to the visitor and back.** So `make_cursor` packs the pair into one short text. `base64` is a way to write anything with harmless letters. **It is not a secret.** Everybody can unpack it, and change it. So `read_cursor` checks everything that comes back: the length, the types, the size of the number, and characters that the database cannot store. Without these checks, a forged cursor would lead to a 500.

```bash
uv run python -m lessons.lesson_44_pagination.step3_better
```

```text
page 1: [1, 2, 3] WyJCb29rIDAwMDAwMCIsIDNd
page 2: [4, 5, 6] WyJCb29rIDAwMDAwMSIsIDZd
```

A new book arrived in between here too. Nothing comes twice.

## 6. Make it fast

```bash
uv run python -m lessons.lesson_44_pagination.measure
```

200,000 books, 20 on each page, the middle of 21 runs. Our computer: 6 cores, 14 GB of memory, Python 3.14.4.

| Page | `OFFSET` | Cursor |
|---|---|---|
| 1 | 1.87 ms | 1.86 ms |
| 100 | 3.17 ms | 2.39 ms |
| 1,000 | 15.25 ms | 2.38 ms |
| 5,000 | 69.55 ms | 2.36 ms |
| 10,000 | **135.96 ms** | **2.34 ms** |

With `OFFSET`, twice as deep means twice as slow. With a cursor, the depth does not matter.

## 7. Trade-offs

| Way | What it costs | When to use it |
|---|---|---|
| `OFFSET` | Slow deep pages, and moving rows | Small lists. Or if people must jump to "page 7" |
| Cursor | Only "next" and "back". No page numbers, and no jumping | Long lists, endless scrolling, programs that read everything |

"Page 1 of 10,000" also needs the **number** of all rows. `count(*)` must look at all of them. Many large websites do not show this number, for this reason.

## What changed in the Smart Library

Until now, nobody could see more than the first 100 books. Now both lists have a next page:

- `GET /books?limit=10&after=10`: the books after number 10
- `GET /loans?limit=10&before=57`: the loans that are older than number 57

Here the order is the number alone. It is unique, and has an index already. So the number of the last entry **is** the cursor, and we need no packing. An empty list means: that was all.

## Remember

- `OFFSET` reads everything that it skips.
- New and deleted rows push the pages around.
- A cursor says "after this one". It is quick everywhere.
- The order must end with something unique.
- A cursor comes from outside. Check it.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [PostgreSQL: LIMIT and OFFSET](https://www.postgresql.org/docs/16/queries-limit.html): skipped rows must still be computed
- `reference/sqlalchemy/doc/build/core/sqlelement.rst`, about `tuple_`
- A second run of [measure.py](measure.py) gave the same picture: 135.97 and 2.36 ms for page 10,000.
- [test_lesson.py](test_lesson.py) checks the claims.
