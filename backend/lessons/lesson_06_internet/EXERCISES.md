# Lesson 6: Exercises

## Easy: name the parts

Look at this exchange. The first part is the request, and the second is the response.

```text
GET /members/7 HTTP/1.1
Host: library.example
Accept-Language: en

HTTP/1.1 200 OK
Content-Type: text/plain
Content-Length: 4

Asha
```

1. What is the path?
2. What is the status code?
3. Name one header in the request, and one in the response.
4. What is the body of the response? Why is `Content-Length` 4?

## Medium: change the answer

Copy `step1_works.py` to `my_server.py` in the same folder. Change it so that:

1. The client asks for `/books/emma`.
2. The server looks at `self.path`. For `/books/dune` it answers `Dune is on shelf 4`. For
   anything else it answers `We do not have that book`.

Hint: put an `if` and an `else` where `answer` is given its value. `else` means "otherwise".
Keep the `b` before both texts. If you see two tracebacks, read the last line of the **first**
one.

Then ask for `/books/dune` too, and check that you still get the shelf.

Last, look at the status the client prints for the missing book. Do you think that number is
right? Lesson 7 returns to this.

## Hard: how long is too long?

1. Copy `step3_better.py` to `my_timeout.py`. Find the line that prints `Silent server:`. Run
   the file with `longest_wait=0.5` in that line, then with `longest_wait=3`. Compare the time
   you waited.
2. A real library server usually answers in 0.2 seconds, but once a day it needs 2 seconds
   for a big report. Which time limit would you choose for a normal question? Which for the
   report? Explain why one limit for both is a poor choice.
3. A member asks to **borrow** a book, and the request times out. Is it safe to send it
   again? What could go wrong?

## Quiz

1. What is the difference between an IP address and a port?
2. What does DNS do?
3. What does it mean that HTTP is stateless?
4. What is the difference between "connection refused" and a timeout?
5. Why is it faster to use a connection again?
