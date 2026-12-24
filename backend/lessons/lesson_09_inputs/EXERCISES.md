# Lesson 9: Exercises

Copy `step3_better.py` to `my_inputs.py` in this folder, and work there. Start it from `backend`:

```bash
uv run uvicorn lessons.lesson_09_inputs.my_inputs:app --reload
```

## Easy: choose the place

Where does each piece of information belong: path, query, body, header or cookie?

1. The number of the member whose page you want
2. The text of a new review
3. "Sort by newest"
4. The name of the program that sends the request
5. A new password
6. "Remember that I closed this message"

## Medium: skip and limit

Add a query value called `skip` to `GET /books`. It says how many books to pass over before the
list starts. Its default is 0, and it may not be negative. `/books?skip=20&limit=2` should give
`["Book 21","Book 22"]`.

Hint: first write `titles = list(BOOKS.values())`. The list starts at place `skip` and ends before
`skip + limit`. For example, `titles[20:22]` means "from place 20, up to but not including place 22". Counting starts at 0.

Check that `/books?skip=-5` is refused.

## Hard: books by number range

Add `GET /books/range`, with two query values, `first` and `last`. It gives back the titles from
`first` to `last`.

1. Both must be 1 or more.
2. If `last` is smaller than `first`, answer 422 with a clear message.
3. Nobody may ask for more than 100 books at once.
4. Think about where in the file it must go.

Hint: `range(first, last + 1)` gives the numbers from `first` to `last`. Near the end of
the library, at book 100,000, give back only the books that exist. Remember that a parameter without a
default must be sent.

## Quiz

1. What is the difference between a path value and a query value?
2. Why did `/books/newest` fail in `step2_breaks.py`?
3. Why must a password never be in the address?
4. What does `Query(ge=1, le=100)` do?
5. A request has the header `X-Role: librarian`. May you trust it?
