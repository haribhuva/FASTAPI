# Lesson 14: Exercises

## Easy: who did it?

Write which part does each job: Uvicorn, Starlette, Pydantic, or your own function.

1. Notices that `pages` is `"many"`, not a number
2. Listens on port 8000
3. Notices that there is no page `/boks`
4. Decides that book 7 is not in the library
5. Turns the bytes from the network into a method and a path

## Medium: read the journey

Start `step3_better.py`, and open http://127.0.0.1:8000/docs. Before each request, **guess** which of the steps 1 to 6 the terminal
will show. Then send it with `POST /books`:

1. `{"title": "Emma", "pages": 474}`
2. `{"title": "Emma", "pages": 0}`
3. `{"title": "Emma", "pages": 474` (without the last bracket)

The page `/docs` makes requests of its own, so the terminal shows steps for those too.

Then visit http://127.0.0.1:8000/boks, and guess again.

## Hard: a hand-made page

In `my_app.py` in this folder, write an ASGI app without any framework:

- `GET /hello` answers with status 200 and the JSON `{"message": "Welcome"}`.
- Every other path answers with 404.
- `GET` is the only method on `/hello`. Every other method answers with 405. (FastAPI itself makes one exception since version 0.170: whoever may `GET` a page may also ask with `HEAD`, which means "only the headers, please". You may leave that out.)

Start from [step1_works.py](step1_works.py). `scope["method"]` holds the method. Start it from `backend`:

```bash
uv run uvicorn lessons.lesson_14_request_journey.my_app:app --reload
```

Then answer: name three things that FastAPI did for you in lesson 8, and that are missing or hand-made here.

## Quiz

1. Is ASGI a program?
2. What are `scope`, `receive` and `send`?
3. Why did the hand-made app fail with a large body, but not with a small one?
4. A visitor gets a 422 with a list of problems in `detail`. Did your function run?
5. Why does FastAPI run a normal `def` function in a helper thread?
