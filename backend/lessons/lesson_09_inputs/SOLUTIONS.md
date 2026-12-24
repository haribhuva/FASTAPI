# Lesson 9: Solutions

## Easy

1. Path. It says which one: `/members/7`.
2. Body. It is new data.
3. Query. It changes how a list is shown.
4. Header. Browsers and other programs send it in `User-Agent`.
5. Body. Never in the address.
6. Cookie. The browser remembers it for you.

## Medium

```python
@app.get("/books")
def list_books(
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
) -> list[str]:
    """Show some books, but never more than 100 at once."""
    titles = list(BOOKS.values())
    return titles[skip : skip + limit]
```

`/books?skip=-5` gives 422, because of `ge=0`. Without it, Python would count from the **end** of the
list, and visitors would see strange books.

## Hard

```python
@app.get("/books/range")
def books_in_range(
    first: Annotated[int, Query(ge=1)], last: Annotated[int, Query(ge=1)]
) -> list[str]:
    """Show the books whose numbers are from first to last."""
    if last < first:
        raise HTTPException(status_code=422, detail="last must not be before first")
    if last - first >= 100:
        raise HTTPException(status_code=422, detail="Ask for at most 100 books")
    found = []
    for number in range(first, last + 1):
        if number in BOOKS:
            found.append(BOOKS[number])
    return found
```

- It must go **above** `/books/{book_id}`. Otherwise `range` would be read as a book number.
- `first` and `last` have no default value, so the visitor must send both.
- The two rules about both numbers together cannot be written with `ge` and `le`, so we check them
  ourselves.
- `if number in BOOKS` protects the end of the library. Without it, asking for 99,999 to 100,005 would
  crash with a `KeyError`.
- From 1 to 100 is exactly 100 books, and `100 - 1` is 99. So the check is `>= 100`, not `> 100`. This
  kind of mistake by one is very common. Test the edge.

## Quiz

1. A path value says which thing you want. A query value narrows down or arranges a list, and often may
   be left out.
2. `/books/{book_id}` was above it, and matched first. FastAPI then tried to read `newest` as a number.
3. Addresses are written in logs and in the browser's history, where others can read them.
4. It accepts only values from 1 to 100. Anything else gets a 422, and your function does not run.
5. No. Anybody can write any header. Part D shows how to prove who somebody is.
