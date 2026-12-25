# Smart Library

This is the real project. It improves after each lesson. Start it from `backend`:

```bash
uv run alembic upgrade head         # make or change the tables
uv run python -m app.add_examples   # three books, only on empty shelves
uv run uvicorn app.main:app --reload --no-proxy-headers --no-access-log
```

`--no-access-log`: we write our own line for each visit. Uvicorn's line would also show what visitors search for (lesson 67).

This folder shows the **newest** state of the project. Older lessons describe how it looked at their time.
So a command from lesson 20 may now ask for a login. `git log --oneline -- app` shows which lessons changed it.

The address in your `.env` file decides where the books are kept. From lesson 36 on, that is PostgreSQL in Docker, so start it first: `docker compose up --detach --wait`. Without an address, the app uses the file `library.db`.

Then open http://127.0.0.1:8000/docs. Since lesson 57, most changes need a librarian. Join with `POST /members`, and then run:

```bash
uv run python -m app.make_librarian your@email.example
```

It shows the number and the name of this member, and asks. Type `yes`. Then run `POST /login` in `/docs`. The browser keeps the cookie, so you are logged in on this page.

Three more things can run beside the app, and it also works without them:

- **Redis** (lesson 72) remembers answers and counts visits. `docker compose up --detach --wait` starts it too. Its address is `LIBRARY_REDIS_URL` in `.env`.
- **The worker** (lesson 83) does jobs, such as letters after a loan: `uv run python -m app.worker`. Without it, the jobs wait in the table `jobs`.
- **The metrics** (lesson 77) are on their own port, if you set `LIBRARY_METRICS_PORT`.

**Ask the Librarian** (lessons 84 to 99) works at once, with a pretend model that is free and needs no key. Two things to know:

- Before the first question, read the books: `uv run python -m app.read_books`. After that, the worker does it for each new or changed book.
- To use a real model, set `LIBRARY_AI_PROVIDER=claude` and `LIBRARY_AI_KEY` in `.env`. **Then each question costs money.** The daily limits stand in `.env`, too. We had no key while writing this course, so this part was tested only against a pretend service.

Since lesson 90, `compose.yaml` uses another image: PostgreSQL 16 with pgvector. Your data stays. Run `docker compose up --detach --wait`, and then `uv run alembic upgrade head`.

How to put the library on the internet is in [docs/DEPLOY.md](../docs/DEPLOY.md). How to look after it, back it up and repair it is in [docs/MAINTENANCE.md](../docs/MAINTENANCE.md). How many visitors it can serve is in lesson 100, and which risks are still open is in lesson 101.

To see whether the app is well, open http://127.0.0.1:8000/health/ready. How to run everything in Docker, with HTTPS in front, stands in lessons 78 and 79.

Run its tests with `uv run pytest app`, and with `TEST_ON=postgres` in front to use PostgreSQL.

It manages books, members, loans and reviews. It also searches books by meaning, and
answers questions through "Ask the Librarian".

| File | What it holds |
|---|---|
| [main.py](main.py) | Makes the app, and joins the parts |
| [database.py](database.py) | The engine, and a session for each request |
| [models.py](models.py) | The tables |
| [login.py](login.py) | Login, logout, and the rules "logged in" and "librarian" |
| [passwords.py](passwords.py) | Slow hashes for passwords |
| [make_librarian.py](make_librarian.py) | Makes a member a librarian, or takes the right away. Only on the server |
| [books.py](books.py) | Everything about books |
| [members.py](members.py) | Everything about members |
| [loans.py](loans.py) | Lending books, and bringing them back |
| [reviews.py](reviews.py) | What members think of books |
| [errors.py](errors.py) | The errors and their answers |
| [request_facts.py](request_facts.py) | A number, a time and a log line for each request |
| [browser_rules.py](browser_rules.py) | Headers that make browsers careful |
| [limits.py](limits.py) | How many requests each visitor may send, and how often one may guess a password |
| [security_log.py](security_log.py) | Writes down wrong logins and the like, and raises an alarm |
| [cache.py](cache.py) | Remembers expensive answers in Redis |
| [breaker.py](breaker.py) | Stops asking a helper that does not answer |
| [health.py](health.py) | Tells a machine whether the app is well |
| [metrics.py](metrics.py) | Numbers about all visits, for Prometheus |
| [jobs.py](jobs.py) | Work for later, written down in the database |
| [worker.py](worker.py) | A program of its own that does these jobs |
| [llm.py](llm.py) | Asks a language model, with a time limit, a fuse and prices |
| [fake_llm.py](fake_llm.py) | The pretend model: free, always the same, and gullible on purpose |
| [pretend_claude.py](pretend_claude.py) | A small server that behaves like the service of Claude, for tests |
| [meaning.py](meaning.py) | Turns texts into embeddings: a fake one and a real one |
| [passages.py](passages.py) | Cuts texts into passages, and finds the nearest |
| [read_books.py](read_books.py) | Makes the passages of all books |
| [ask.py](ask.py) | "Ask the Librarian": answers with sources |
| [assistant.py](assistant.py) | An assistant with three tools. It changes nothing |
| [summaries.py](summaries.py) | What readers think of a book, summed up by the worker |
| [ai_budget.py](ai_budget.py) | How much money the AI may spend in a day |
| [ai_text.py](ai_text.py) | Puts foreign texts into boxes, and removes links from answers |
| [clean_up.py](clean_up.py) | Deletes what nobody needs any more. The worker starts it once an hour |
| [load_test.py](load_test.py) | Sends many visitors to your own app, and shows how long they wait |
| [once.py](once.py) | Makes a thing only once, also with many threads |
| [check_answers.py](check_answers.py) | An exam for the assistant, with [ask_questions.json](ask_questions.json) |
| [slow_questions.py](slow_questions.py) | A log line for each slow question to the database |
| [settings.py](settings.py) | The settings |
| [add_examples.py](add_examples.py) | Puts three books on empty shelves |
| [migrate.py](migrate.py) | Runs the migrations from Python, for tests and lessons |
| [practice_database.py](practice_database.py) | Empty PostgreSQL databases for lessons and tests |
| [practice_redis.py](practice_redis.py) | A corner of Redis for lessons and tests |
| [conftest.py](conftest.py) | Gives each test its own database |

Lessons 8 to 17 talk about code in `main.py`. In lesson 18 we moved it into these files.
Until lesson 30, the books and members lived in dictionaries, `BOOKS` and `MEMBERS`, with a lock for each. In lesson 31
they moved into the database.
