# Lesson 51: CORS, trusted hosts, safe headers and compression

After this lesson you can tell browsers exactly who may use your API, and how careful they must be.

## 1. The problem

Your frontend runs at `http://localhost:5173`, and your API at `http://localhost:8000`. The API works in `/docs`. But in your frontend, the browser says: "blocked by CORS policy".

On the internet, somebody advises: "Allow everything with `*`." The error disappears. Did you repair something, or did you take a door off its hinges?

## 2. First principles

Asha is logged in to the library. In another tab, she opens a page with "free prizes". A script on that page could ask **our** API, and the browser might send Asha's cookie with it.

So browsers have a rule. An **origin** is the beginning of an address: the scheme, the host and the port. `http://localhost:5173` and `http://localhost:8000` are two different origins, because the port differs.

> A script may only read answers from its own origin. For others, the **server** must allow it.

This permission is a header in the answer. The whole agreement is called **CORS** (cross-origin resource sharing).

```mermaid
sequenceDiagram
    participant P as Script on localhost:5173
    participant B as Browser
    participant A as API on localhost:8000
    P->>B: get me /books
    B->>A: GET /books, Origin: http://localhost:5173
    A-->>B: the books, Access-Control-Allow-Origin: http://localhost:5173
    B-->>P: is it the same? then here they are
```

**In the library:** the browser is a careful messenger. He brings letters from any office. But he hands a letter to a stranger only if the sender wrote "for this person" on it.

**Where this picture stops being accurate:** the API has done the work already, and has sent the answer. CORS protects only the **reading** in a **browser**. `curl` and Python programs do not care. **CORS is not a login.**

For unusual requests, such as a `DELETE` or one with JSON, the browser asks first with an `OPTIONS` request: "may I?" This is called a **preflight**.

## 3. Make it work

From [step1_works.py](step1_works.py):

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type"],
)
```

`allow_credentials=True` means: cookies may come along. (We have no real browser in a test. So `may_page_read` in [library.py](library.py) reads the headers, and decides like a browser.)

```bash
uv run python -m lessons.lesson_51_browser_rules.step1_works
```

```text
without a rule, our frontend: False
with a rule, our frontend:    True
with a rule, a stranger:      False
```

## 4. Make it break

[step2_breaks.py](step2_breaks.py) follows the advice from the internet: `allow_origins=["*"], allow_credentials=True`.

```bash
uv run python -m lessons.lesson_51_browser_rules.step2_breaks
```

```text
a stranger reads Asha's loans: True
Click here: http://free-prizes.example/new-password?code=4711
```

1. **The star.** A browser does not accept `*` together with cookies. So the middleware is "helpful": with `allow_credentials=True`, it repeats the origin of whoever asks. Now **every** website may read Asha's loans. (Modern browsers often keep the cookie back in this situation. That is a second lock, and you will meet it in lesson 56. Do not rely on it alone.)
2. **The forged host.** Each request names the server in the `Host` header. Our app built the link for a new password from it. An attacker asks for a new password **for Asha**, and writes their own host. Asha gets a real mail from our library, with a link to the attacker. When she clicks, the secret code is theirs.

## 5. Make it right

From [step3_better.py](step3_better.py):

```python
app.add_middleware(GZipMiddleware, minimum_size=1_000, compresslevel=5)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost"])
app.add_middleware(CORSMiddleware, allow_origins=[FRONTEND], ...)
app.add_middleware(SafeHeaders)
```

- **CORS:** name each origin exactly.
- **TrustedHostMiddleware:** only requests for our own names get in.
- **SafeHeaders:** a small pure middleware, as in lesson 50. It adds three headers:

| Header | What it tells the browser |
|---|---|
| `X-Content-Type-Options: nosniff` | Do not guess what kind of file this is. An uploaded "picture" must not suddenly run as a script |
| `Content-Security-Policy: frame-ancestors 'none'` | Nobody may show our pages inside a frame, and trick people into clicking |
| `Referrer-Policy: no-referrer` | Do not tell other websites which of our pages the visitor came from |

`SafeHeaders` is the outermost layer. So refused requests have the headers too.

```bash
uv run python -m lessons.lesson_51_browser_rules.step3_better
```

```text
a forged host: 400 Invalid host header
X-Content-Type-Options: nosniff
Content-Security-Policy: frame-ancestors 'none'
Referrer-Policy: no-referrer
Content-Encoding: gzip
Content-Length: 566
unpacked: 6585 bytes
```

## 6. Make it fast

The last two lines are **compression**. The server packs the answer, and the browser unpacks it.

```bash
uv run python -m lessons.lesson_51_browser_rules.measure
```

Our computer: 6 cores, 14 GB of memory, Python 3.14.4.

| 100 books | Size | Time to pack |
|---|---|---|
| Not packed | 6,585 bytes | 0 |
| Level 1 | 565 bytes | 72 µs |
| Level 5 | 566 bytes | 144 µs |
| Level 9 | 570 bytes | 253 µs |

- Our invented titles are very similar, so they can be packed extremely well. Real books save less.
- Here, a higher level costs more time, and saves nothing.
- One short answer grows from 26 to **44** bytes. So `minimum_size=1_000` leaves small answers alone.

Pictures and videos are packed already. The middleware leaves them alone.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| Exact origins | One more setting for each frontend | An open API without cookies may use `*` |
| Trusted hosts | A new name must be added, or nobody gets in | If a proxy in front checks it already |
| `frame-ancestors 'none'` | Nobody can embed your pages | If partners should embed them |
| Compression in the app | Work for the processor | If the proxy does it (lesson 79) |

One trap: the answer to a **crash** (500) is made outside of our layers (lesson 50). It has no CORS header. So the browser shows a "CORS error" to the frontend, although the real problem is a crash. Look into the log of the server first.

## What changed in the Smart Library

- [app/main.py](../../app/main.py) has all these layers.
- `allowed_origins` and `allowed_hosts` are settings, because they differ on each computer. In `.env`, a list is written like this: `["localhost", "127.0.0.1"]`.
- [app/browser_rules.py](../../app/browser_rules.py) holds the safe headers.

## Remember

- CORS says which **websites** may read answers in a browser. It is no login.
- Never allow `*` together with cookies.
- Do not build links from the `Host` header without a list of trusted names.
- Pack large texts, and leave small ones alone.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/fastapi/docs/en/docs/tutorial/cors.md` and `reference/fastapi/docs/en/docs/advanced/middleware.md`
- [MDN: CORS](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS)
- The installed Starlette, `middleware/cors.py`: with `*` and `allow_credentials=True`, it answers with the origin that asked
- [test_lesson.py](test_lesson.py) checks the claims.
