# Lesson 32: Exercises

## Easy: decide

What should happen to the children when the parent is deleted? Choose: go too, refuse, or stay without a parent.

1. Parent: an order in a shop. Children: the lines of the order.
2. Parent: a customer. Children: their paid bills.
3. Parent: a shelf. Children: the books on it.
4. Parent: a photo. Children: the comments under it.

## Medium: shelves

In `my_shelves.py` in this folder, write two classes with a `Base` of their own:

- `Shelf`, with an `id` and a `name`
- `Book`, with an `id`, a `title`, a `shelf_id` (the column) and a `shelf` (the link). A book **may** be without a shelf.

When a shelf is deleted, its books stay, without a shelf. Use `ondelete="SET NULL"` at the foreign key, and `passive_deletes=True` at the relationship. A column that may be empty has the type `Mapped[int | None]`, and a link that may be empty has the type `Mapped[Shelf | None]`.

In `test_my_shelves.py`, test that the book is still there after its shelf was deleted. `make_engine(file, Base)` from [library.py](library.py) makes the tables of your `Base`.

```bash
uv run pytest lessons/lesson_32_cascades/test_my_shelves.py
```

## Hard: a clear reason

`remove_book` in [step3_better.py](step3_better.py) returns `True` or `False`. A librarian wants to know **who** has the book.

In `my_removal.py`, write `remove_book(session, book_id) -> list[str]`. It returns the names of the members who have the book, or an empty list if the book was deleted.

- Read the names first, with `book.loans`.
- Even so, the `try` around the commit is still needed. Why? What do you return there?

Test both cases.

## Quiz

1. What is the difference between a foreign key and a relationship?
2. What does `back_populates` do?
3. What does SQLAlchemy do with the children if you say nothing?
4. What is an orphan?
5. Why is `passive_deletes=True` so much faster for a book with many reviews?
