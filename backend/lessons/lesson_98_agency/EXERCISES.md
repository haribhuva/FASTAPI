# Lesson 98: Exercises

Attack only your own local app.

## Easy: may the assistant do this alone?

1. Show the loans of the member.
2. Delete the account of the member.
3. Send a mail to another member.
4. Put a book on the member's own wish list.

## Medium: links that we allow

Answers should be able to lead to a book. The model writes `{book:3}`. In `my_links.py`, write `split(answer: str, known: set[int]) -> list[str | int]`. It cuts the answer into texts and book numbers. A number that is not in `known` stays a normal text. The page then builds the links itself.

Why is this safer than "allow links that begin with our address"?

## Hard: a button that means exactly one thing

The member presses "Borrow Kim?". In the meantime, somebody could have changed the suggestion. In `my_button.py`, write

- `offer(secret: bytes, member_id: int, book_id: int, now: float) -> str`, which makes a signed text that is good for 5 minutes,
- `accept(secret: bytes, member_id: int, offer: str, now: float) -> int`, which returns the `book_id`, or raises a `ValueError` if it is changed, too old, or belongs to somebody else.

Use `hmac` (lessons 56 and 66). When is this worth the work, and why does our app not need it?

## Quiz

1. Why is the text of our own model "foreign"?
2. What is dangerous about a picture in Markdown?
3. What does "excessive agency" mean?
4. Why does `suggest_loan` not lend the book?
5. After escaping, 5 of 7 were still "dangerous". Why?
