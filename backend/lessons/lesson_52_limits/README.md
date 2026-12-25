# Lesson 52: Limits for the body, and for the number of requests

After this lesson you can stop one greedy visitor from taking the library away from all others.

## 1. The problem

Somebody writes a small program that asks for every book, 500 times each second. Perhaps they are hostile. Perhaps they only made a mistake in a loop. For your app it is the same: all others wait.

Somebody else sends a review with 50 million letters. Your server reads it all into its memory, and only then sees that it is too long.

## 2. First principles

Everything that a visitor can use must have an end:

- **How large** may one request be?
- **How many** requests may one visitor send?

The second one is called **rate limiting**. We need a **name** for the visitor, a **counter**, and a **clock**. If it is too much, we answer **429** ("too many requests"), with a header `Retry-After`.

**In the library:** each visitor has a small bowl with tokens at the door. Each visit costs one token. A helper puts a new token into each bowl from time to time, but never more than fit into it.

**Where this picture stops being accurate:** nobody runs round and fills thousands of bowls. When a visitor comes, we calculate how many tokens have arrived since the last visit.

## 3. Make it work

The simplest idea is in [step1_works.py](step1_works.py). Divide the time into minutes, and count in each one:

```python
window = int(self.clock() // self.seconds)
key = (visitor, window)
self.counts[key] = self.counts.get(key, 0) + 1
return self.counts[key] <= self.limit
```

`time.monotonic` is a clock that only runs forward. Nobody can turn it back, so it is right for measuring time. We give the clock in from outside. Then a test can use its own clock, and need not wait.

```bash
uv run python -m lessons.lesson_52_limits.step1_works
```

```text
Asha: [True, True, True, True, True, False, False]
Ben:  True
```

## 4. Make it break

```bash
uv run python -m lessons.lesson_52_limits.step2_breaks
```

```text
in 0.2 seconds, Asha got 10 requests through
with a new forged address each time: 100
remembered visitors: 100100
a review with 50 million letters: 200
```

1. **The edge.** Five requests at the end of one minute, five at the beginning of the next. That is twice as many as allowed, in a moment.
2. **A forged name.** The app believed the header `X-Forwarded-For`. The visitor writes this header, so they can be a new person each time.
3. **The memory.** The counters are never deleted. The protection itself fills up the memory.
4. **The body** has no limit.

## 5. Make it right

### A bucket of tokens

From [step3_better.py](step3_better.py). `size` is the size of the bucket, and `each_second` says how quickly it fills up:

```python
tokens, since = self.buckets.pop(visitor, (float(self.size), now))
tokens = min(self.size, tokens + (now - since) * self.each_second)
allowed = tokens >= 1
self.buckets[visitor] = (tokens - 1 if allowed else tokens, now)
if len(self.buckets) > self.most_visitors:
    self.buckets.pop(next(iter(self.buckets)))
```

- A new visitor has a full bucket. So a browser may load a page with ten requests at once.
- There is no edge between two minutes.
- `pop` takes the visitor out, and then we put them back **at the end** of the dictionary. So the first one in the dictionary has been quiet for longest. `next(iter(...))` finds this first one, and we forget it if there are too many.
- A `Lock` protects the dictionary, as in lesson 20. Our middleware alone would not need it, because it runs in the event loop. But a normal `def` route may use the same class one day.

The middleware `RateLimit` takes the address from `scope["client"]`. This is the other end of the connection.

**Careful:** Uvicorn believes `X-Forwarded-For` by itself if the request comes from your own computer (`127.0.0.1`), because a proxy often runs there. Then our limit has the same hole again. So without a proxy, start the app with `--no-proxy-headers`.

### A limit for the body

FastAPI can do it by itself. You know it from lesson 21, for one route. Now we set it for the whole app:

```python
app = FastAPI(max_body_size=1_000_000)
```

FastAPI looks at the header `Content-Length` first. And it counts the bytes that really arrive, because a visitor may send no length, or a wrong one.

```bash
uv run python -m lessons.lesson_52_limits.step3_better
```

```text
[200, 200, 200, 200, 200, 429, 429]
Retry-After: 1
announced: 413
in pieces: 413
normal: 200
```

## 6. Make it fast

```bash
uv run python -m lessons.lesson_52_limits.measure
```

Our computer: 6 cores, 14 GB of memory, Python 3.14.4. A body with 50 MB of nonsense, in 500 pieces:

| | Answer | Time | Memory |
|---|---|---|---|
| Without a limit | 422 | 292 ms | **100 MB** |
| With a limit of 1 MB | 413 | **6 ms** | 1 MB |

Without the limit, the app holds the body twice: the pieces, and all of them joined. Ten such visitors at once need 1 GB.

One look into the bucket needs 3.5 µs. You will not notice it.

## 7. Trade-offs

| Way | What it costs | When not to use it |
|---|---|---|
| Fixed window | Twice as many at the edge | If the limit must be exact |
| Bucket of tokens | A little more thinking | Hardly ever |
| Name = network address | A whole school may share one address. And with IPv6, one visitor may have very many | After the login, count for each member |
| Counting in memory | Each copy of the app counts alone, and a restart forgets | With several copies. Then count in Redis (lesson 82) |

**Behind a proxy** (lesson 79), every request comes from the address of the proxy. Then all visitors would share one bucket. Then you want Uvicorn to read `X-Forwarded-For`. It does that only for requests from `127.0.0.1`, or from a proxy that you name in `--forwarded-allow-ips`. The proxy must overwrite whatever the visitor wrote there.

Rate limiting does not stop an attack from a hundred thousand computers. That needs help in front of your server.

## What changed in the Smart Library

- [app/main.py](../../app/main.py): no body above 1 MB.
- [app/limits.py](../../app/limits.py): each address may send 60 requests at once, and then 10 each second. Both are settings.
- `RateLimit` lies inside of the CORS layer. So a frontend can read the 429, and show a friendly text. Preflights are answered further outside, so they are not counted.
- [app/README.md](../../app/README.md) starts the app with `--no-proxy-headers`.

## Remember

- Everything needs an end: size, number, time, memory.
- 413 means too large, 429 means too many. Send `Retry-After`.
- Never believe a name that the visitor writes.
- The protection must not have an endless memory itself.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/fastapi/docs/en/docs/advanced/request-body-limits.md`
- [MDN: 429 Too Many Requests](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/429)
- [Uvicorn: Settings](https://www.uvicorn.org/settings/), about `--forwarded-allow-ips`
- [OWASP: Unrestricted Resource Consumption](https://owasp.org/API-Security/editions/2023/en/0xa4-unrestricted-resource-consumption/)
- [test_lesson.py](test_lesson.py) checks the claims.
