# Lesson 18: Exercises

## Easy: which moment?

When should each of these happen: at **import**, at the **start** of the app, or in a **request**?

1. Define the class `NewBook`
2. Open the database
3. Read the number of the asked book
4. Read a file with a million titles, which never changes
5. Find out which member is asking

## Medium: a group for reviews

In `my_reviews.py` in this folder, write a router with the prefix `/reviews` and the tag `reviews`:

- `GET /reviews` gives all reviews, as a list of texts.
- `POST /reviews/{book_id}` takes the text from the query (`text: str`), and adds it to a list in memory. The status is 201.

In a **second** file, `my_main.py`, make an app and join the router. Start `my_main`, and check `/docs`.

Which file imports the other? Draw the arrow.

## Hard: a visitor counter with a whole life

In `my_counter.py`, write an app that counts requests:

- A dependency `open_counter` with `scope="lifespan"` yields the dictionary `{"visits": 0}`. When the app stops, it prints the last number.
- `GET /` adds 1, and answers with the number of visits.

In `test_my_counter.py`, write two tests:

1. Two visits inside **one** `with TestClient(app)` block give 1 and then 2.
2. A visit in a **new** block gives 1 again.

Then start the app with uvicorn, visit `/` twice, press Ctrl+C, and find the last number in the terminal.

(Many visitors at the same moment could disturb this shared counter. That is fine for now. Lesson 20 repairs it.)

What does the second test tell you about data that lives only in memory?

## Quiz

1. What does `prefix` save you from writing?
2. Why does a circular import fail?
3. Why is it bad to open a database while Python reads the file?
4. What happens in a test if you use `TestClient(app)` without `with`, and the app has a lifespan dependency?
5. What is refactoring, and why do tests help with it?
