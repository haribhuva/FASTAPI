# Lesson 101: Exercises

Attack only your own local app.

## Easy: put them in order

Give each finding two numbers from 1 to 3, how likely and how bad. Which one do you repair first?

1. If you send 200 letters as a name, the app answers 422, but the text of the error is ugly.
2. Every member can see the loans of all others, by changing a number in the address.
3. Somebody who has already broken into the server could read the log files.

## Medium: find the slow pattern

A colleague checks tags for books with this pattern:

```python
re.fullmatch(r"([a-z]+-?)+", tag)
```

`[a-z]+` means "one or more small letters", `-?` "a hyphen or none", and `( )+` "this group, once or more". `science-fiction` is allowed. In `my_tags.py`, write

- `slow_text(length: int) -> str`, which returns a text of this length that takes the pattern very long,
- `is_tag(tag: str) -> bool`, which accepts and refuses the same tags, but is always quick. You may also write it without a pattern.

Begin with a length of 20, and go up **one by one**. What happens to the time? It is not the same as in the lesson.

## Hard: delete my account

This is an open risk of our app. In `my_account.py`, write `delete_account(db: Session, member_id: int) -> bool` for the models of the Smart Library:

- A member who still has a book at home cannot go. Return `False`, and change nothing.
- Otherwise the member, their reviews, logins, lending keys and AI bills are deleted. Return `True`.
- The summaries of the books that they have reviewed go, too. Why?
- Somebody could borrow a book at the same moment. What do you lock?

Then think: what do you still have about this person, outside of the database?

## Quiz

1. Why is a list such as the OWASP Top 10 not enough?
2. What are the two numbers behind a risk?
3. Why did 55 people who joined at once close the library for everybody?
4. The limit for new members did not solve the problem. Why did we build it anyway?
5. Why should a finding come with a proof?
