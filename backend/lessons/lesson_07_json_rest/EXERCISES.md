# Lesson 7: Exercises

## Easy: choose the code

Which status code fits each case?

1. A member asks for book 12, and it exists.
2. A librarian adds a new book.
3. A visitor who has not logged in asks to see their loans.
4. A member tries to delete a book, but only librarians may do that.
5. Somebody sends a book with `"copies": "many"`.
6. The database is broken, so the program fails.
7. Two members want the last copy. The second one is too late.

## Medium: design the reviews

Members can write reviews of books. Write a table like the one in the lesson, with the method,
the address, and the good result, for:

1. Showing all reviews of book 7
2. Adding a review to book 7
3. Changing only the text of review 31
4. Removing review 31

Then explain what is wrong with `GET /deleteReview/31`. Think about what a `GET` promises.

## Hard: read data that you do not trust

In `my_reader.py`, write `read_book(text)`. It takes JSON text, and gives back a status code
and a dictionary:

- Good data gives `200` and the book.
- Text that is not JSON gives `400` and a clear `detail`.
- JSON without a `title` gives `422` and a clear `detail`.

Try it with these three:

```python
examples = ['{"title": "Emma"}', "{title: Emma}", '{"copies": 2}']
```

Start the file with `import json`.

Hints: `json.loads` raises `json.JSONDecodeError` when it cannot read the text.
`"title" not in data` asks "is the title missing?"

The example texts are written by hand on purpose. They play the part of a stranger's data.

Then try it with `'["Emma"]'`. That is correct JSON. Is your answer sensible?
`isinstance(data, dict)` asks "is this a dictionary?"

## Quiz

1. What is the difference between a Python dictionary and JSON?
2. What does the first digit of a status code tell you?
3. What is the difference between 401 and 403?
4. Why is `/books/7` with the method `DELETE` better than `/deleteBook`?
5. Which is more dangerous to send twice, `GET` or `POST`? Why?
