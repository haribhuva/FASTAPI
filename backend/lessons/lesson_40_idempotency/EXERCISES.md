# Lesson 40: Exercises

## Easy: may I repeat it?

The answer got lost. Is it harmless to send the same request again?

1. `GET /books/1`
2. `PUT /books/1` with the title "Dune"
3. `POST /books/1/reviews` in our app. (Look at the primary key of `Review`.)
4. `POST /loans` without a key
5. "Set the copies to 5"
6. "Add 5 copies"

## Medium: a whole basket

A member borrows several books together. In `my_basket.py` in this folder, write `lend_basket(session, book_ids, member_id) -> bool`: all books, or none. Lock the books with `with_for_update=True`, in a good order.

In `test_my_basket.py`, make two books with one copy each. Two members want both books at the same moment, but in a different order: `[1, 2]` and `[2, 1]`. Use a `ThreadPoolExecutor(2)` and a `Barrier(2)`, as in [step2_breaks.py](step2_breaks.py). Each visitor calls `session.connection()` and then `start.wait()`, so that both really begin together. Exactly one of them must hear "yes", and there must be no error.

`Book`, `Loan` and `Base` come from `lessons.lesson_39_last_copy.library`.

```bash
uv run pytest lessons/lesson_40_idempotency/test_my_basket.py
```

## Hard: try it with the real app

1. Start the database, run `uv run alembic upgrade head`, add the examples, and start the app. Add one member (`POST /members`). If your numbers differ from those below, use your own.
2. Send this command twice:

   ```bash
   curl -i -X POST http://127.0.0.1:8000/loans \
     -H "Content-Type: application/json" -H "Idempotency-Key: my-first-wish" \
     -d '{"book_id": 2, "member_id": 1}'
   ```

   `-i` also shows the status, `-X` chooses the method, `-H` adds a header, and `-d` is the body. A `\` at the end says that the command goes on in the next line.
3. Compare both answers. How many copies does `GET /books/2` show?
4. Send it with the same key, but with `"book_id": 3`.
5. Send it twice **without** the header. What is different?
6. Who should invent the key: the visitor's program or our app? And when must the program take a **new** key?

## Quiz

1. What is a deadlock?
2. Why does a fixed order prevent it?
3. A visitor gets no answer. What are the two possible reasons?
4. Why do we add the key without looking for it first?
5. Why are the key and the loan saved in one transaction?
