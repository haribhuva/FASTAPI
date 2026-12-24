# Lesson 16: Exercises

## Easy: what must come back?

Which of these must be given back after use? Write "yes" or "no".

1. An open file
2. The number of a book
3. A connection to a database
4. Today's date
5. A room that only one visitor may use at a time

## Medium: how many visitors are inside?

In `my_visitors.py` in this folder, keep the number of visitors in a dictionary: `INSIDE = {"count": 0}`.

Write a dependency `count_visitor` that adds 1 before the request, and takes 1 away afterwards, in every case. It yields nothing useful, so
write only `yield`, with the type hint `Iterator[None]`. Use it in the decorator, as in lesson 15:

`x += 1` is short for `x = x + 1`, and `x -= 1` takes one away. Both also work with `INSIDE["count"]`.

- `GET /desk` shows how many are inside, as `{"inside": 1}`.
- `GET /broken` raises a `RuntimeError`.

Visit `/broken` three times, and then `/desk`. The answer must still be 1.

## Hard: a test that finds a leak

In `test_my_visitors.py`, write a test that visits `/broken`, and then checks that `INSIDE["count"]` is 0.

One hint: the test client normally raises the app's own errors inside your test. To get a normal 500 answer, make it with
`TestClient(app, raise_server_exceptions=False)`.

Then remove `try` and `finally` from your dependency, and run the test again. What does it say?

## Quiz

1. After a good visit, does the code after `yield` run before or after the answer is sent? And after an error?
2. Why did a simple 404 lose a key in step 2?
3. Why do we take the key **before** `try`, and not inside it?
4. You catch an error in the dependency and do not raise it again. What do you lose?
5. When is `scope="function"` useful?
