# Lesson 6: Solutions

## Easy

1. `/members/7`
2. `200`
3. In the request: `Host` or `Accept-Language`. In the response: `Content-Type` or
   `Content-Length`.
4. `Asha`. It has four letters, and each of these letters takes one byte. The client uses this
   number to know when the answer is complete.

## Medium

In `do_GET`, replace the line that sets `answer`:

```python
        if self.path == "/books/dune":
            answer = b"Dune is on shelf 4"
        else:
            answer = b"We do not have that book"
```

And in the client's part, change the path:

```python
            client.request("GET", "/books/emma")
```

```text
Server: somebody asked for /books/emma
Client: status 200 OK
Client: type   text/plain
Client: answer We do not have that book
```

The status still says `200 OK`, although the book was not found. A person can read the text,
but a program looks at the number first. So this answer misleads other programs. Lesson 7
fixes it.

## Hard

1. You wait about 0.5 seconds, and then about 3 seconds. The silent server never answers, so
   you always wait for the whole limit.
2. There is no single right answer. About 1 second is reasonable for a normal question: well
   above 0.2, but short enough that people learn quickly about a failure. The report needs
   more than 2 seconds, perhaps 5. With one limit of 1 second, the report always fails. With
   one limit of 5 seconds, every normal failure makes people wait far too long.
3. It is not safe without more protection. Perhaps the server lent the book, and only the
   answer was lost. Sending the request again could lend a second copy. Asking a question
   again is usually harmless. Changing something again may not be. Lesson 40 shows the cure.

## Quiz

1. The IP address finds the computer. The port finds one program on that computer.
2. It turns a name that people can remember into an IP address.
3. Each request stands alone. The server does not remember earlier ones by itself.
4. "Refused" means that nothing is listening there, and you learn it at once. A timeout means
   that no answer came in time, and you do not know why.
5. Opening a connection takes time. Using it again skips that step.
