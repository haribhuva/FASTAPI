# Lesson 50: Request numbers, timing, and two styles of middleware

After this lesson you can follow one request through your log, and choose between the simple and the quick style of middleware.

## 1. The problem

Asha writes: "I got an error at about ten o'clock." At ten o'clock, 400 people were in the library. Which lines in the log belong to Asha? And was the page slow for her, or for everybody?

## 2. First principles

Give each request a **number of its own**. Write it on every log line, and send it to the visitor. Then Asha can say "my number is 5c78...", and you find everything in a second. This number is called a **request ID**.

The best place is a middleware: it sees each request at the beginning and at the end. So it can also measure the time.

**In the library:** at the entrance, each visitor gets a ticket with a number. Each clerk writes this number on every note.

**Where this picture stops being accurate:** a visitor may bring a ticket from another office, so that both offices can follow the same person. That is useful. But a visitor could also bring a ticket on which something quite different is written. We come to that.

## 3. Make it work

From [step1_works.py](step1_works.py):

```python
@app.middleware("http")
async def request_facts(request, call_next):
    number = uuid.uuid4().hex
    start = time.perf_counter()
    response = await call_next(request)
    milliseconds = (time.perf_counter() - start) * 1000
    logger.info("%s %s %s %s %.1f ms", number, ...)
    response.headers["X-Request-ID"] = number
    return response
```

```bash
uv run python -m lessons.lesson_50_request_ids.step1_works
```

```text
library.visits f2727e5dec79464cb29eab252902ab75 GET /books 200 2.9 ms
the visitor sees f2727e5dec79464cb29eab252902ab75
```

## 4. Make it break

[step2_breaks.py](step2_breaks.py) believes the number that a visitor sends. It also has a second weakness.

```bash
uv run python -m lessons.lesson_50_request_ids.step2_breaks
```

```text
7
library.visits: the director logged in /books 200
(no line about /broken)
```

1. **A forged line.** The visitor sent `7`, a line break, and a text. Now the log says that the director logged in. Nobody did. Whoever reads the log is deceived. This is called **log injection**.
2. **A missing line.** `/broken` crashed. The error flew through our middleware, so `logger.info` was never reached. The most interesting request of the day is not in the log.

## 5. Make it right

[step3_better.py](step3_better.py) uses the other style: **pure ASGI**. It is a class that wraps the app, exactly as in lesson 14.

```python
class RequestFacts:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        ...

        async def send_with_number(message):
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
                MutableHeaders(scope=message)["X-Request-ID"] = number
            await send(message)

        try:
            await self.app(scope, receive, send_with_number)
        finally:
            logger.info(...)


app.add_middleware(RequestFacts)
```

- `__call__` makes an object usable like a function. So `RequestFacts(app)` is an ASGI app again.
- There is no `response` object here. The answer passes through `send` in pieces (lesson 14). So we give the app **our own** `send`. It looks at the first piece, adds the header, and passes everything on. `nonlocal` means: change the variable `status` of the function around it.
- `finally` runs after a crash too. Nobody told us a status then, so it is still 500. (This time also contains background tasks, because `self.app` returns only after them. In the simple style, `call_next` returns earlier.)
- `GOOD_NUMBER.fullmatch(sent)` allows only 8 to 64 letters, digits and `-`. Everything else gets a new number.
- `%r` writes the path as Python would show it. A line break becomes the two characters `\n`. So one visit is always one line.

```bash
uv run python -m lessons.lesson_50_request_ids.step3_better
```

```text
shop-4711 GET '/books' 200 3.9 ms
5c784727c4d94ebbbae83ebbf6f840e0 GET '/books' 200 2.9 ms
6d40cefe82fc4e3c829ea372e27fdbda GET '/broken' 500 0.8 ms
```

### The number on every log line

A route deep inside also writes into the log. Must every function pass the number on? No. Python has a **ContextVar**: a variable that has its own value for each request, even if many run at the same time.

```python
request_id: ContextVar[str] = ContextVar("request_id", default="-")

request_id.set(number)  # in the middleware
request_id.get()  # anywhere, during the same request
```

A **logging filter** sees each line before it is written. Ours adds the number, and the format can use it: `[%(request_id)s]`.

## 6. Make it fast

What does one layer cost, if it does nothing at all? [measure.py](measure.py) calls the app directly, without a network.

```bash
uv run python -m lessons.lesson_50_request_ids.measure
```

Our computer: 6 cores, 14 GB of memory, Python 3.14.4.

| Layers | Simple style (`@app.middleware`) | Pure ASGI |
|---|---|---|
| none | 261 µs | 261 µs |
| 1 | 1,220 µs | 262 µs |
| 10 | **7,160 µs** | **268 µs** |

(1,000 µs are 1 ms.) A second run gave almost the same.

The simple style builds a `Request` and a `Response`, and starts a helper task that carries the answer from one layer to the next. This costs roughly 0.7 to 1 ms for each layer. In the pure style, a layer is only one more function call.

Is that important? A question to the database often needs a millisecond too. So one simple layer does not hurt. Ten do.

## 7. Trade-offs

| | Simple style | Pure ASGI |
|---|---|---|
| Easy to read | yes | You must know `scope`, `receive` and `send` |
| Cost | about 1 ms | almost nothing |
| Change the body of an answer | easy | difficult, since it comes in pieces |
| A `ContextVar` that the **route** sets | not visible in the middleware | visible, but only from an `async def` route |
| Good for | A few small things, and first attempts | Whatever runs for every request for years |

## What changed in the Smart Library

- [app/request_facts.py](../../app/request_facts.py) has the pure middleware, the `ContextVar` and the filter. A line looks like this: `INFO library.visits [5c78...] GET '/books' 200 2.9 ms`.
- [app/errors.py](../../app/errors.py): the `error_id` of a 500 is now the request number. The answer to a crash is made **outside** of our middleware, so this function adds the header itself.

## Remember

- One number for each request: in every log line, and in the answer.
- Never write a visitor's text into the log without a check.
- `finally`, so that crashes are logged too.
- The simple style is comfortable. The pure style is much cheaper.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/fastapi/docs/en/docs/advanced/middleware.md`
- [Starlette: Middleware](https://www.starlette.io/middleware/), about `BaseHTTPMiddleware`, its limits, and pure ASGI middleware
- [Python: contextvars](https://docs.python.org/3/library/contextvars.html)
- [test_lesson.py](test_lesson.py) checks the claims.
