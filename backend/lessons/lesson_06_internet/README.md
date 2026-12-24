# Lesson 6: How the internet works

After this lesson you can follow a request from one computer to another and back, and
explain why every request needs a time limit.

## 1. The problem

A member is at home. She wants to know if the library has *Dune*. The book list is on the
library's computer, not on hers.

How does her computer ask? Which computer should it ask, out of billions? How does the
library's computer understand the question? And what if no answer ever comes?

## 2. First principles

### Two roles

One computer has something. Another wants it. So we have two roles:

- The **client** asks.
- The **server** waits for questions and answers them.

A web browser is a client. So is a phone app. The Smart Library will be a server.

These are roles, not kinds of machine. One computer can play both. In this lesson, yours
will.

### Finding the right computer

To send a letter you need an address. Every computer on a network has one too, called an
**IP address**, such as `203.0.113.7`. A **network** is a group of connected computers, and
the **internet** joins networks all over the world.

People remember names better than numbers. So a system called **DNS** works like a phone book.
It turns a name such as `library.example` into an IP address.

One computer can run many servers at once. A **port** is a number that says which one you
want. Think of the IP address as the building, and the port as the door.

One address is special: **`127.0.0.1`** always means "this computer". The name for it is
**localhost**. We use it to practise safely.

Before they can talk, the client and the server open a **connection**, which is an open line
between two programs.

### Speaking the same language

Both sides must agree on how to write a question and an answer. Such an agreement is a
**protocol**. The web's protocol is **HTTP**.

An HTTP question is a **request**. An HTTP answer is a **response**. Each has the same few
parts:

| Part | In the request | In the response |
|---|---|---|
| First line | What you want: `GET /books/dune` | How it went: `200 OK` |
| **Headers** | Facts about the question | Facts about the answer, such as its type |
| **Body** | Data you send, if any | The answer itself |

`GET` means "please give me this". `/books/dune` is the **path**, which says what you want.
`200` is a **status code**, a number that says how it went. The next lesson explains these
properly.

Written out in full, one exchange looks like this:

```text
GET /books/dune HTTP/1.1
Host: library.example

HTTP/1.1 200 OK
Content-Type: text/plain
Content-Length: 18

Dune is on shelf 4
```

The first two lines are the request, and the rest is the response. `HTTP/1.1` is the version
of the protocol. **An empty line ends the headers.** Anything after it is the body.

```mermaid
sequenceDiagram
    participant C as Client
    participant D as DNS
    participant S as Server
    C->>D: Where is library.example?
    D-->>C: At 203.0.113.7
    C->>S: Open a connection
    S-->>C: Ready
    C->>S: Request: GET /books/dune
    S-->>C: Response: 200 OK, "Dune is on shelf 4"
```

**In the library:** a visitor (client) walks to the front desk (server) and asks a question
(request). The librarian answers (response).

**Where this picture stops being accurate:** a librarian remembers the visitor's last
question. HTTP does not. Each request stands alone, as if from a stranger. This is called
being **stateless**. Later we learn how an app still knows who you are.

### What about HTTPS?

With plain HTTP, a computer between the two can read the messages, like a postcard.
**HTTPS** is HTTP inside a sealed envelope. Lesson 79 sets it up. On your own computer, plain
HTTP is fine, because the messages never leave it.

## 3. Make it work

[step1_works.py](step1_works.py) runs a tiny server **and** a client in one program:

```bash
uv run python lessons/lesson_06_internet/step1_works.py
```

```text
Server: somebody asked for /books/dune
Client: status 200 OK
Client: type   text/plain
Client: answer Dune is on shelf 4
```

You have just seen a complete trip: a request, then a response.

This is the server's part. You do not need to write code like this. FastAPI will do it for
us. Just find the parts of a response:

```python
answer = b"Dune is on shelf 4"
self.send_response(200)
self.send_header("Content-Type", "text/plain")
self.send_header("Content-Length", str(len(answer)))
self.end_headers()
self.wfile.write(answer)
```

| Line | Part of the response |
|---|---|
| `send_response(200)` | The first line. It went well. |
| `Content-Type` | A header: "this is plain text". |
| `Content-Length` | A header: how long the body is, so the client knows when it is complete. `len` counts the bytes, and `str` turns that number into text. |
| `wfile.write(answer)` | The body. |

The `b` before the quotes makes **bytes**. Networks carry bytes, which are small numbers. Each
simple letter is stored as one of them.

In the file, these lines are inside `class FrontDesk(BaseHTTPRequestHandler):`. The brackets
mean "start from a class that Python already has, and add to it". Python calls `do_GET` for
each `GET` request, and `self.path` is the path that was asked for.

And this is the client's part:

```python
client = HTTPConnection("127.0.0.1", server.server_port, timeout=5)
client.request("GET", "/books/dune")
response = client.getresponse()
print("Client: answer", response.read().decode())
```

It gives the address and the port, sends the request, and waits for the response. Then
`.read()` takes the body, as bytes, and `.decode()` turns the bytes into text. `timeout=5` is a
time limit. The next section shows why we need it.

The server asked for port `0`, which means "give me any free port". `server.server_port` is the
one it got. The server runs in a **thread**, which lets one program do two things at once. Lesson 20 explains
threads.

## 4. Make it break

Networks are not reliable. Cables break, and servers get stuck. A clear "no" is easy to
handle. **Silence** is much worse.

[step2_breaks.py](step2_breaks.py) starts a server that accepts visitors but never answers:

```bash
uv run python lessons/lesson_06_internet/step2_breaks.py
```

```text
Client: waiting for an answer...
Still nothing after 5.0 seconds.
Without a limit, this client would still be waiting.
```

**Python's own tool has no limit unless you set one.** This is the dangerous line:

```python
client = HTTPConnection("127.0.0.1", port)
```

It would wait, and wait. We could not show you that, so our demo adds `timeout=5` only to make
the program end. (You can ignore the `socket` lines in the file. They make the silent server.)

Now remember that one program can be a server **and** a client. Suppose 100 visitors ask your
app a question. For each one, your app asks another server, which is silent. Your app is now
holding 100 unfinished questions, and nothing shows an error. This is how one slow service can
stop a whole app.

## 5. Make it right

Decide how long you are willing to wait. That limit is a **timeout**. Then say clearly what
went wrong. This is from [step3_better.py](step3_better.py):

```python
client = HTTPConnection("127.0.0.1", port, timeout=longest_wait)
try:
    client.request("GET", path)
    return client.getresponse().read().decode()
except TimeoutError:
    return "The library is not answering. Please try again later."
except ConnectionRefusedError:
    return "The library is closed. Nothing is listening there."
finally:
    client.close()
```

`TimeoutError` and `ConnectionRefusedError` are Python's names for these two failures. A `try`
can have both `except` and `finally`. As in lesson 5, `finally` closes the connection whatever
happened, even after a `return`.

```bash
uv run python lessons/lesson_06_internet/step3_better.py
```

```text
Silent server: The library is not answering. Please try again later.
We waited 0.5 seconds.
Closed server: The library is closed. Nothing is listening there.
```

These are two different failures:

| What happened | What it means |
|---|---|
| Connection refused | The computer answered, but no server is behind that door. You usually learn this at once. |
| Timeout | No answer came in time. **You do not know why.** |

**A timeout does not tell you that the work was not done.** Perhaps the server lent the book,
and only its answer was lost. If you simply ask again, you might borrow it twice. Lesson 40
solves this.

**The limit of this limit:** Python starts counting again each time some data arrives. A server
that sends a tiny piece every moment can take longer than your timeout. It protects you from
silence, not from slowness.

## 6. Make it fast

Opening a connection takes time. What if we keep it open, and use it for many requests?

[measure.py](measure.py) tries both ways. It sends 500 requests, 5 times over, and shows the
middle result. It takes about 8 seconds, and is quiet at first:

```bash
uv run python lessons/lesson_06_internet/measure.py
```

A **millisecond** (ms) is one thousandth of a second. One real run on this computer:

| Way of asking | Time for each request |
|---|---|
| Before: a new connection each time | 1.701 ms |
| After: one connection for all | 1.189 ms |

Using the connection again took about 30% less time.

Here, both sides are on the same computer, so messages travel no distance. Between distant
computers, opening a connection needs extra trips back and forth, so we expect a bigger
saving. We have not measured that here.

Even on one open connection, HTTP still treats each request as if from a stranger.

You will meet this idea again. In lesson 27, we keep connections to a **database** open for
the same reason.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| A short timeout | Slow but healthy answers are thrown away | Work that is known to take long. Set a longer limit, not "no limit" |
| A long timeout | People wait longer to learn about a failure | A page that a person is watching |
| Keeping connections open | Each one uses memory on both sides | A single request, never repeated |

## What changed in the Smart Library

Nothing in `app/` yet. In lesson 8, FastAPI takes over the server's part. We will write only
the rules for our books.

## Remember

- The client asks. The server answers.
- The IP address finds the computer. The port finds the program on it.
- A request and a response each have a first line, headers and a body.
- HTTP does not remember you.
- Never wait without a limit.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/fastapi/docs/en/docs/deployment/https.md`, about DNS, IP addresses, ports and
  HTTPS
- `step1_works.py` and `measure.py` use Python's own `http.server`. Python's own notes
  warn against using `http.server` on an open network. We use it only to learn, on this
  computer.
- The table comes from one real run of [measure.py](measure.py). A second run gave 1.703 ms
  and 1.175 ms. We turned on a setting that sends small answers at once. Without it, one shared
  connection can be much slower with this simple server.
- We checked the slow server separately: with a timeout of 0.5 seconds, an answer sent in small
  pieces took 1.8 seconds and raised no error.
- [test_lesson.py](test_lesson.py) checks the programs, and that Python sets no time limit by
  itself. Run it with `uv run pytest lessons/lesson_06_internet`. It takes a few seconds,
  because one test really waits. You do not need to read it yet.
- The addresses `203.0.113.7` and `library.example` are reserved for examples. They are not
  real servers.
