# Lesson 49: What middleware is, its order, and when a dependency is better

After this lesson you can put shared logic in the right place.

## 1. The problem

Every answer of the library needs a certain header. We have twenty routes. You could write the line twenty times, and forget it in route 21. A dependency on every route helps, but a 404 for an unknown address never reaches a route. So there the header is missing.

## 2. First principles

In lesson 14 you saw that an ASGI app is a function: `app(scope, receive, send)`. So you can put another function **around** it, as with a decorator (lesson 4). This is **middleware**: code that wraps the whole app.

```mermaid
flowchart LR
    V["Visitor"] --> O["outer layer"] --> I["inner layer"] --> R["routes"]
    R --> I --> O --> V
```

Each layer sees the request on its way in, and the answer on its way out. So the order matters. The outer layer is the first one in, and the last one out.

**In the library:** the middleware is the doorman. Everybody passes him twice, even people who only ask for a room that does not exist. The dependency is the clerk at one desk, who knows what this desk is about.

**Where this picture stops being accurate:** a doorman stands beside the building. A middleware is wrapped around the app. If it does not call the app, nobody gets in at all.

## 3. Make it work

From [step1_works.py](step1_works.py):

```python
@app.middleware("http")
async def write_down(request, call_next):
    visits.append(f"in:  {request.method} {request.url.path}")
    response = await call_next(request)  # here the rest of the app does its work
    visits.append(f"out: {response.status_code}")
    response.headers["X-Library"] = "Smart Library"
    return response
```

`call_next` is the next layer. Everything before this line happens on the way in. Everything after it happens on the way out. A middleware must be `async def`, so nothing in it may block (lesson 19).

```bash
uv run python -m lessons.lesson_49_middleware.step1_works
```

```text
/books 200 Smart Library
/nothing-here 404 Smart Library
in:  GET /books
     list_books
out: 200
in:  GET /nothing-here
out: 404
```

The unknown address has the header too.

## 4. Make it break

It is tempting to do everything there. [step2_breaks.py](step2_breaks.py) protects the office with it:

```python
if request.url.path.startswith("/office") and "x-office-key" not in request.headers:
    raise HTTPException(401, "Only for the office")
```

```bash
uv run python -m lessons.lesson_49_middleware.step2_breaks
```

```text
/office/report 500 Internal Server Error
/reports/office 200 "secret numbers"
```

Two mistakes:

1. **We wanted 401, and got 500.** The part that turns an `HTTPException` into an answer lies **inside** of our middleware. Out here, nobody catches it.
2. **The report was given away.** Somebody added a second address for the same report. The middleware knows only the text of the path. It does not know which function will run.

## 5. Make it right

From [step3_better.py](step3_better.py):

```python
async def close_at_night(request, call_next):
    if request.app.state.closed:
        return JSONResponse({"detail": "The library is closed"}, status_code=503)
    return await call_next(request)


office = APIRouter(dependencies=[Depends(only_office)])
```

- A middleware that says no **returns** an answer. It does not raise an `HTTPException`. (`app.state` is a place for your own values that belong to the whole app.)
- The rule of the office is a dependency on the **router**. It is glued to the routes, and not to the text of an address.

And the order:

```python
app.middleware("http")(close_at_night)  # added first: inside
app.middleware("http")(add_name)  # added last: outside, so it sees every answer
```

(This is the same as `@app.middleware("http")`, but the order can be seen in one place.) **The last one that you add is the outermost one.**

```bash
uv run python -m lessons.lesson_49_middleware.step3_better
```

```text
/office/report 401
/reports/office 401
at night: 503 Smart Library
```

At night, `close_at_night` answers by itself. The outer layer still adds the header.

## 6. Make it fast

Middleware runs for **every** request, also for those that do not need it. So keep it small, and never ask the database there without a good reason. In the next lesson, we measure what a layer costs. The result is a surprise.

## 7. Trade-offs

| | Middleware | Dependency |
|---|---|---|
| Runs for | Every request, even a 404 | Only the routes that ask for it |
| Knows | The path as a text, and the headers | The checked input, the session, the route |
| Can | Change every answer | Give a value to the route |
| An error | You build the answer yourself | `HTTPException` works |
| In a test | Always there | Can be replaced (lesson 24) |

**A simple rule:** is it about the **transport** (headers, time, size, a number for the log)? Then middleware. Is it about the **library** (who may do what)? Then a dependency.

## What changed in the Smart Library

Nothing yet. In lessons 50 to 52, it gets several layers.

## Remember

- Middleware wraps the whole app. Each layer sees a request twice.
- Added last means outermost.
- In a middleware, return an answer. Do not raise an `HTTPException`.
- Rules about permission belong to the routes, and not to the text of a path.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/fastapi/docs/en/docs/tutorial/middleware.md`, with the order of several layers
- `reference/fastapi/docs/en/docs/tutorial/handling-errors.md`, about `HTTPException`
- [test_lesson.py](test_lesson.py) checks the claims.
