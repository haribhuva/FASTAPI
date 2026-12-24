# Lesson 30: Exercises

## Easy: what is sent?

Which SQL does each line send? Answer with `INSERT`, `UPDATE`, `SELECT` or "nothing".

```python
book = Book(title="Kim", author="Rudyard Kipling")  # 1
session.add(book)  # 2
session.flush()  # 3
book.copies = 4  # 4
session.commit()  # 5
print(book.title)  # 6
print(book.author)  # 7
```

Check your answers with `my_order.py` in this folder. Use `open_library` and `listen` from `lessons.lesson_29_identity.library`, and `show` from `lessons.lesson_30_flush.step1_works`. Look at [step1_works.py](step1_works.py) to see how they are used. In the output, `-` means "nothing".

```bash
uv run python -m lessons.lesson_30_flush.my_order
```

## Medium: a book and its first loan

In `my_first_loan.py`, write `add_and_lend(session, title, author, member) -> int`. It adds a new book, and at once a `Loan` for it. It returns the number of the book. **It does not commit.** The caller does.

`Book` and `Loan` come from `lessons.lesson_28_core_orm.models`. `Loan(book_id=..., member=...)` needs the number of the book. How do you get it?

In `test_my_first_loan.py`, test two things: after a `commit()` of the caller, both rows exist. After a `rollback()` of the caller, neither exists. `open_library(tmp_path)` gives you an engine.

```bash
uv run pytest lessons/lesson_30_flush/test_my_first_loan.py
```

## Hard: a small detective story

A colleague shows you this function, and says: "It works in my test, but in the app, it is an error."

```python
def rename(new_session: sessionmaker[Session], book_id: int, title: str) -> Book:
    with new_session() as session:
        book = session.get(Book, book_id)
        book.title = title
        session.commit()
        return book
```

1. In `test_my_rename.py`, copy the function, and write a test that shows the error. (What must the test do with the returned book?) `sessionmaker(open_library(tmp_path))` gives you `new_session`. `Session` and `sessionmaker` come from
   `sqlalchemy.orm`, and `DetachedInstanceError` from `sqlalchemy.orm.exc`.
2. Name **two** ways to repair it, without changing what the function returns.
3. Which one would you choose for a web app? Why?

## Quiz

1. What is the difference between flush and commit?
2. Why does the Session do an autoflush before a question?
3. Why is an object expired after a commit?
4. How do you get the number of a new row before the commit?
5. Name two reasons against a commit inside a loop.
