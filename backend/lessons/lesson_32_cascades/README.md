# Lesson 32: Relationships and cascades

After this lesson you can move from a book to its loans in Python, and decide what happens to them when the book is deleted.

## 1. The problem

A librarian deletes an old book. What should happen to its reviews? They are useless without the book, so they may go too.

And its loans? Somebody has that book at home! If the loan disappears, nobody will ever ask for the book again.

If you do not decide, SQLAlchemy decides for you. And its choice may surprise you.

## 2. First principles

In lesson 26, a foreign key joined two tables by a **number**. In Python, we want to go from one **object** to the other:

- from a book to the list of its loans: `book.loans`
- from a loan to its book: `loan.book`

Such a link is called a **relationship** too. (In lesson 26, the word meant the link between two tables. Here it is the link between two objects.) It makes no new column. It only uses the foreign key that is already there.

When you delete a parent, there are three honest answers for its children:

| Answer | Example |
|---|---|
| The children go too | Reviews of a deleted book |
| Deleting is refused while there are children | A book that somebody has at home |
| The children stay, without a parent | Books of a deleted shelf: they still exist |

To pass an action on from parent to child is called a **cascade**.

Ask one question: **can the child exist without its parent?** If not, ask a second one: **would somebody miss it?**

**In the library:** the reviews are notes stuck inside the book. The loan is a card in another box.

**Where this picture stops being accurate:** notes inside a book go with it by nature. In a database, nothing goes by itself. You must say it.

## 3. Make it work

From [library.py](library.py):

```python
class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]

    # Reviews belong to the book, and go with it.
    reviews: Mapped[list[Review]] = relationship(
        back_populates="book", cascade="all, delete-orphan", passive_deletes=True
    )


class Review(Base):
    __tablename__ = "reviews"

    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id", ondelete="CASCADE"))
    stars: Mapped[int]

    book: Mapped[Book] = relationship(back_populates="reviews")
```

- `Review` is written further down in the file. In a type hint, that is allowed: Python 3.14 reads it only when it is needed.
- `Mapped[list[Review]]` means **many**. `Mapped[Book]` means **one**.
- `relationship(...)` makes the link. SQLAlchemy finds the foreign key by itself.
- `back_populates` says: these two are the same link, seen from both sides. If you change one side, the other one follows.

We explain `cascade` and `passive_deletes` in section 5.

Now you no longer need to think of numbers. From [step1_works.py](step1_works.py):

```python
emma = Book(title="Emma")
emma.reviews.append(Review(stars=5))
emma.reviews.append(Review(stars=4))
loan = Loan(member="Asha", book=emma)
session.add(emma)
session.commit()
```

```bash
uv run python -m lessons.lesson_32_cascades.step1_works
```

```text
before saving: 1 loan, number None
stars: [5, 4]
Asha has Emma number 1
```

- We set only `loan.book`. But `emma.loans` had one loan at once. That is `back_populates`.
- We added only `emma` to the Session. The reviews and the loan came with it.
- The Session saved the book first, took its number, and wrote it into the reviews and the loan. In lesson 30, you needed a `flush()` for that.

## 4. Make it break

```bash
uv run python -m lessons.lesson_32_cascades.step2_breaks
```

```text
1. delete Emma, which has a review
   NOT NULL constraint failed: reviews.book_id
   UPDATE reviews SET book_id=? WHERE reviews.id = ?
2. delete Dune, which Asha has at home
   done. Loans left: 0
```

**1. A strange message.** In [step2_breaks.py](step2_breaks.py), the relationship to the reviews says nothing about deleting. We wanted to **delete a book**, and get an error about an **UPDATE of the reviews**?

This is SQLAlchemy's choice when you say nothing: it cuts the link. It sets `book_id` to `NULL` in every review. Here, the column refuses that. If the column allowed `NULL`, there would be no error at all, and you would collect reviews that belong to
nothing.

**2. A lost book.** The loans have `cascade="all, delete-orphan"`. Somebody copied this from the internet, to get rid of the first error. Now deleting Dune also deletes Asha's loan. There is no warning. The book is still at Asha's home, and nobody knows it.

The second mistake is much worse than the first, because it is silent.

## 5. Make it right

Each relationship gets its own decision.

**Reviews go with the book:**

```python
reviews: Mapped[list[Review]] = relationship(
    back_populates="book", cascade="all, delete-orphan", passive_deletes=True
)
```

- `cascade="all, delete-orphan"` means: what happens to the book also happens to its reviews. An **orphan** is a review that you have taken out of the list. It is deleted too.
- `ondelete="CASCADE"` at the foreign key lets the **database** delete them. You know this from lesson 26.
- `passive_deletes=True` tells SQLAlchemy to leave all reviews that are not on the desk to the database. The next section shows why.

**A lent book must stay:**

```python
loans: Mapped[list[Loan]] = relationship(back_populates="book", passive_deletes="all")
```

- `passive_deletes="all"` means: do not touch the loans at all when a book is deleted. Then the foreign key speaks, and the database refuses.

From [step3_better.py](step3_better.py):

```python
def remove_book(session: Session, book_id: int) -> bool:
    """Delete a book with its reviews. Return False if somebody has it."""
    session.delete(session.get_one(Book, book_id))
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        return False
    return True
```

`get_one` is like `get`. But if the row is missing, it raises an error, and does not give `None`.

```bash
uv run python -m lessons.lesson_32_cascades.step3_better
```

```text
after taking one review out: 1
remove Emma: True
reviews left: 0
remove Dune: False
loans left: 1
```

**Why it works:** the rule stands in the **table**. It holds even when somebody deletes a book with plain SQL. SQLAlchemy only knows about it, and stays out of the way.

(In SQLite, this needs `PRAGMA foreign_keys = ON`, as in lesson 26. Our `make_engine` does that.)

## 6. Make it fast

```bash
uv run python -m lessons.lesson_32_cascades.measure
```

We deleted one book with 10,000 reviews, on our computer (6 cores, 14 GB of memory, Python 3.14.4):

| Who deletes the reviews? | Time |
|---|---|
| The Session, in Python | 523.5 ms |
| The database, with `ondelete` and `passive_deletes=True` | 22.2 ms |

Without `passive_deletes`, the Session first reads all 10,000 reviews, makes an object from each, and then names every single one in a `DELETE`. The database needs one command: "delete this book".

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| `cascade="all, delete-orphan"` | One command can delete very much | If a child is of any use without its parent |
| The database refuses | You must catch the error, and explain it | If the children are useless |
| Saying nothing | Links are cut, or you get a strange error | Never. Always decide |

**Deleting is final.** In many libraries, a book is never deleted. It gets a column such as `removed_on`, and the lists leave it out. That is called a **soft delete**. It keeps the history, but then **every** question must remember to leave out the removed books.

## What changed in the Smart Library

The app now has all four tables of our plan: **books, members, loans and reviews**.

| Request | What it does |
|---|---|
| `POST /loans` | A member borrows a book. 409 if no copy is left |
| `DELETE /loans/{loan_id}` | The book comes back |
| `POST /books/{book_id}/reviews` | A member reviews a book, once |
| `GET /books/{book_id}/reviews` | All reviews of a book, up to a limit |
| `DELETE /books/{book_id}` | Deletes a book with its reviews. 409 if somebody has it |

You find them in [loans.py](../../app/loans.py), [reviews.py](../../app/reviews.py) and [books.py](../../app/books.py).

Three details in this code are worth a look:

- `Book.copies + 1` in `bring_back`. (Lesson 39 improves this function once more.) Here the **database** adds the 1. With `+= 1`, Python would calculate with the number that it has read. If two members bring a copy back at the same moment, one of the two would be lost.
- `sqlite_autoincrement` in `models.py`. Without it, SQLite may give an old number to a new loan (lesson 25). Then a repeated "bring back loan 1" could end the loan of somebody else.
- `PUT /books/{book_id}` no longer accepts `copies`. They change through loans now, and correcting a title must not touch them.

You will also see `lazy="raise"`, `joinedload` and `GET /loans`. The next lesson explains them.

`POST /loans` still has a weak point: two members can take the last copy at the same moment. We know it, and lesson 39 repairs it.

## Remember

- A relationship links objects. It uses the foreign key.
- `back_populates` joins both sides.
- For each relationship, decide what deleting means. Never copy a cascade without thinking.
- Put the rule into the table, and let the database do the work.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/sqlalchemy/doc/build/orm/cascades.rst`, about cascades, orphans and `passive_deletes`
- `reference/sqlalchemy/doc/build/orm/basic_relationships.rst`, about one to many and `back_populates`
- The numbers came from real runs. A second run of [measure.py](measure.py) gave 531.7 and 22.6 ms.
- [test_lesson.py](test_lesson.py) checks the claims. You do not need to read it.
