# Lesson 95: Exercises

## Easy: tool, server or API?

1. Only our own assistant should see the loans of a member.
2. Three teams use three different assistants. All want to search our books.
3. The app on the phone shows a list of books.
4. A colleague offers you a server "that can do everything on your computer".

## Medium: a third tool

In `my_server.py`, make a server with a tool `count_books() -> int`. Use `open_library` from `server.py`. Write a client with `Client(server)`, without a second program, as in [step3_better.py](step3_better.py).

## Hard: a wall in the database

`read_only_hint` protects nothing. In `my_wall.py`, write `open_to_read(path: str) -> Engine` for a SQLite file that can really only be read. (Look for `mode=ro` in the SQLite documentation, "URI filenames". In Python, this is `sqlite3.connect("file:...?mode=ro", uri=True)`. With `create_engine("sqlite://", creator=connect)`, SQLAlchemy opens its connections with your own function `connect`.) Show with a test that `SELECT` works and `DELETE` fails.

How do you get the same in PostgreSQL?

## Quiz

1. What do client and server do in MCP?
2. Why must a stdio server not use `print`?
3. What does `read_only_hint` protect?
4. What did the server do with an unknown field?
5. What do 200 connected tools cost, even if nobody uses them?
