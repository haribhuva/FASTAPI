# Lesson 7: JSON, status codes and REST

After this lesson you can design clear web addresses and clear replies for the library.

## 1. The problem

In the last lesson, our server answered `Dune is on shelf 4`. A person understands that. But
what about a phone app that wants to show the title in one box and the shelf in another? It
would have to guess where the title ends.

Worse, when a book was missing, the server said `200 OK` and `We do not have that book`. A
program looks at the number first, so it believes that all is well.

And how should an app ask to **add** a book? Is the address `/addBook`, or `/new-book`, or
`/books/create`? If every address follows a different idea, nobody can guess anything.

We need three agreements: how to write **data**, how to report the **result**, and how to
name **addresses**.

## 2. First principles

### Data: JSON

The two sides may use different languages. The server may use Python, and the phone may not.
So we need a way to write data that every language can read.

**JSON** is that way. It is **text** with strict rules:

| In Python | In JSON |
|---|---|
| `{"title": "Dune"}` | `{"title": "Dune"}` |
| `["Dune", "Emma"]` | `["Dune", "Emma"]` |
| `2` | `2` |
| `True` and `False` | `true` and `false` |
| `None` | `null` |

In JSON, text and labels always use **double** quotes, `"`. Python also accepts single quotes,
`'`. JSON does not. And labels can never be left without quotes.

They look alike, but they are not the same thing. A Python dictionary is a value inside a
running program. JSON is a line of text that you can send or save.

### The result: status codes

A status code has three digits. **The first digit tells you the kind of result:**

| Starts with | Meaning | In plain words |
|---|---|---|
| 2 | Success | "Done." |
| 3 | Redirection | "Look in another place." |
| 4 | Client error | "**You** need to change something." |
| 5 | Server error | "**We** have a problem." |

A few codes start with 1. You will rarely see them.

These are the ones we use most:

| Code | Name | When |
|---|---|---|
| 200 | OK | Here is what you asked for |
| 201 | Created | The new book is saved |
| 204 | No Content | Done, and there is nothing to send back |
| 400 | Bad Request | We cannot even read what you sent |
| 401 | Unauthorized | We do not know who you are |
| 403 | Forbidden | We know who you are, and you may not do this |
| 404 | Not Found | There is no such book |
| 409 | Conflict | This clashes with how things are now, such as a book already on loan |
| 422 | Unprocessable Content | The data you sent breaks our rules |
| 500 | Internal Server Error | Our program failed |

The difference between 4 and 5 matters. After a 4, sending the same thing again will usually
fail again. After a 5, the request may have been fine.

### Addresses: REST

**REST** is a set of ideas for designing web services. The part we use most is simple.
Here, "address" means the **path** from lesson 6, such as `/books/7`. It does not mean the IP
address.

- **The address names a thing**, not an action. A thing is called a **resource**.
- **The method says what to do with it.** The **method** is the word at the start of a
  request, such as `GET`. (This is not the method of a class from lesson 4. It is the same
  word for a different idea.)

| Method | Meaning | Example | Result |
|---|---|---|---|
| `GET` | Read | `GET /books` | All books |
| `GET` | Read | `GET /books/7` | Book number 7 |
| `POST` | Create | `POST /books` | Adds a book |
| `PUT` | Replace | `PUT /books/7` | Replaces all the facts of book 7 |
| `PATCH` | Change a part | `PATCH /books/7` | Changes only some facts |
| `DELETE` | Remove | `DELETE /books/7` | Removes book 7 |

So we do not write `/getBook` or `/deleteBook`. The method already says that. Once you know
`/books`, you can guess `/members`.

An address can also go inside another: `GET /members/3/loans` means "the loans of member 3".

The set of requests that a program accepts from other programs is called its **API**.

**In the library:** the address is the shelf label, and the method is what you ask the
librarian to do there.

**Where this picture stops being accurate:** a librarian will not let you remove a book just
because you asked. An API will, unless we write that check ourselves. Part D is about this.

### May I ask twice?

`GET` only reads. Asking ten times changes nothing. `PUT` and `DELETE` do change things, but
doing them twice leaves the library in the same state as doing them once. (The second `DELETE`
may answer 404, because the book has already gone.)

`POST` is different. Two `POST` requests may add **two** books. Remember the timeout from
lesson 6: this is why repeating a request can be dangerous.

## 3. Make it work

[step1_works.py](step1_works.py) turns a book into JSON, and back:

```python
text = json.dumps(book)
received = json.loads(text)
```

`json` comes with Python, so the file starts with `import json`. The `s` at the end stands for "string", another word for text.
`dumps` writes text, and `loads` reads text.

```bash
uv run python lessons/lesson_07_json_rest/step1_works.py
```

```text
Sent over the network: {"id": 1, "title": "Dune", "copies": 2, "on_loan": false, "review": null}
It is now: str
After reading it back: Dune 2
Same as before? True
```

Look at `false` and `null`. They are JSON's words, not Python's. And `str` is Python's name for
text.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) has a function that answers with a status code and a body.
It gives back **two** values at once, with a comma between them. We receive them like this:

```python
status, body = get_book(1)
```

The first value goes to `status`, and the second to `body`. The function makes two mistakes:

```bash
uv run python lessons/lesson_07_json_rest/step2_breaks.py
```

```text
Book 1: 200 {"title": "The "Little" Prince"}
The client cannot read it: Expecting ',' delimiter: line 1 column 17 (char 16)
Book 99: 200 {"message": "no such book"}
The client believes it worked, and tells the member to come and collect it.
```

**Mistake 1: JSON glued together by hand.** This is the line:

```python
return 200, '{"title": "' + BOOKS[book_id] + '"}'
```

Text may sit inside single quotes, and then it can contain double quotes. `+` between two texts
joins them. It works for *Dune*, so it seems fine. Then a title
with quotes arrives. JSON uses quotes to mark where text ends, so the client thinks that the
title ends after `The `. The message says that it expected a "delimiter", which is a separating
mark, at the `L` of `Little`. One unusual book breaks the answer.

**Mistake 2: a false "OK".** Book 99 does not exist, but the code is 200. The client trusts it.
A member now travels to the library for nothing. No error was shown anywhere.

## 5. Make it right

From [step3_better.py](step3_better.py):

```python
def get_book(book_id: int) -> tuple[int, str]:
    """Return a status code and a body."""
    if book_id not in BOOKS:
        return HTTPStatus.NOT_FOUND, json.dumps({"detail": "Book not found"})
    return HTTPStatus.OK, json.dumps({"id": book_id, "title": BOOKS[book_id]})
```

- `tuple[int, str]` is the type hint for "two values: a whole number, then text".
- `not in` asks "is this missing from the dictionary?"
- `HTTPStatus.NOT_FOUND` is Python's name for 404. A name is easier to read than a number.
- `json.dumps` writes the JSON for us.

```bash
uv run python lessons/lesson_07_json_rest/step3_better.py
```

```text
Sent: {"id": 1, "title": "The \"Little\" Prince"}
200 Come and collect: The "Little" Prince
Sent: {"detail": "Book not found"}
404 Sorry: Book not found
```

**Why it works:** `json.dumps` knows all the rules. It puts a mark, `\`, before each quote
inside the title, which means "this quote is part of the text". `json.loads` removes the marks
again. And the client can now trust the number.

**The rule to keep:** never glue values into a language that has its own rules. Use the tool
made for it. The same rule stops a famous attack on databases, in lesson 63.

## 6. Make it fast

A member wants one book. An easy but lazy design sends the **whole** list, and lets the phone
search it. [measure.py](measure.py) compares that with sending one book, using 100,000 books:

```bash
uv run python lessons/lesson_07_json_rest/measure.py
```

One real run. Each time is the middle one of 7 tries. (For the small answer, each try is the
average of 10,000 repeats.) The time covers writing the JSON and reading it back:

| Request | Size of the answer | Time |
|---|---|---|
| Before: `GET /books`, everything | 7,555,580 bytes | 693 ms |
| After: `GET /books/99999`, one book | 74 bytes | 0.019 ms |

The size is about 100,000 times smaller. This does not include finding the book, or the
journey over a network, which would make the big answer even slower.

So good addresses are not only tidy. They let a client ask for exactly what it needs. When a
client does want a list, we send one page at a time. Lesson 44 shows how.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| JSON | It is bigger than special formats, and has no type for dates | Photos and films. Send the file itself |
| Exact status codes | You must think about each case | Do not invent rare ones. The table above is enough for most apps |
| REST addresses | Some actions do not fit a "thing", such as "log in" | When an action is clearer. One honest exception is better than a strange address |

## What changed in the Smart Library

We have a plan for its addresses:

| Request | Meaning | Good result | If it fails |
|---|---|---|---|
| `GET /books` | List the books | 200 | |
| `GET /books/7` | Show one book | 200 | 404 |
| `POST /books` | Add a book | 201 | 422 if the data breaks our rules |
| `PATCH /books/7` | Change some facts | 200 | 404 |
| `DELETE /books/7` | Remove a book | 204 | 404 |
| `POST /loans` | Borrow a book | 201 | 409 if no copy is left |

Look at the last one. Borrowing sounds like an action. But a **loan** is a thing: it has a
member, a book and a date. So we **create a loan**.

You have finished Part A. In lesson 8, this plan becomes a real API.

## Remember

- JSON is text that every language can read. In a program, never glue it together. Use
  `json.dumps`.
- 2 is success, 4 is the client's problem, 5 is the server's problem.
- Never answer 200 when something failed.
- The address names a thing. The method says what to do.

Now try the [exercises](EXERCISES.md). Then do
[Checkpoint A](../checkpoint_a/README.md). Build its task yourself before asking to see a
solution.

## Sources and checks

- `reference/fastapi/docs/en/docs/tutorial/response-status-code.md`, about status codes
- `reference/fastapi/docs/en/docs/tutorial/first-steps.md`, about methods
- `reference/fastapi/docs/en/docs/tutorial/handling-errors.md`, where errors also use the word
  `detail`
- The names of the codes come from Python's own `http.HTTPStatus`.
- The table comes from one real run of [measure.py](measure.py). A second run gave 708 ms and
  0.018 ms.
- [test_lesson.py](test_lesson.py) checks these claims. Run it with
  `uv run pytest lessons/lesson_07_json_rest`. You do not need to read it yet.
