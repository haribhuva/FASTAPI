# Roadmap

103 lessons in 7 parts, with a checkpoint after each part.

**Status:** ⬜ not written yet, ✅ lesson written, tested and reviewed

**Type:**
- **core**: do these in order.
- **optional**: safe to skip and return to later. No core lesson depends on one.

"Needs" lists the most important earlier lessons.

## Part A: Foundations

| Status | # | Title | After it, you can | Needs | Type |
|---|---|---|---|---|---|
| ✅ | 1 | Your toolbox: uv, packages, error messages | Run a project and find the cause of an error | – | core |
| ✅ | 2 | Git basics | Save, compare and undo work safely | 1 | core |
| ✅ | 3 | Functions, type hints, exceptions, first test | Write a small function and prove it works | 1 | core |
| ✅ | 4 | Classes and decorators | Explain what `@something` does | 3 | core |
| ✅ | 5 | Context managers and generators | Clean up safely and handle data piece by piece | 4 | core |
| ✅ | 6 | How the internet works | Follow a request from client to server and back | 3 | core |
| ✅ | 7 | JSON, status codes and REST | Design clear web addresses and replies | 6 | core |

### ⬜ Checkpoint A

**Review quiz**
1. Why does each project get its own set of packages?
2. In a long error message, which line do you read first, and why?
3. What does a type hint do, and what does it not do?
4. Why is a generator useful for a very large file?
5. Who is at fault with a 404 status code, and who with a 500?

**Build it yourself:** a small program that reads a JSON list of loans and prints the
overdue ones. Broken data must give a clear message. Write at least three tests. Start
with the [instructions and sample data](lessons/checkpoint_a/README.md).

## Part B: FastAPI core

| Status | # | Title | After it, you can | Needs | Type |
|---|---|---|---|---|---|
| ✅ | 8 | First API and automatic docs | Run and test the first Smart Library API | 4, 7 | core |
| ✅ | 9 | Path, query, body, header and cookie inputs | Choose the right place for each input | 8 | core |
| ✅ | 10 | Pydantic validation | Reject bad data at the door | 9 | core |
| ✅ | 11 | Separate input and output models | Stop private fields leaking out | 10 | core |
| ✅ | 12 | Settings and secrets | Keep passwords out of code | 10 | core |
| ✅ | 13 | Waiting vs working: async basics | Explain `async`, `await` and the event loop | 5, 8 | core |
| ✅ | 14 | Under FastAPI: a request's full journey | Say what Uvicorn, ASGI, Starlette and Pydantic each do | 10, 13 | core |
| ✅ | 15 | Dependency injection | Share logic without copying it | 9 | core |
| ✅ | 16 | Dependencies with `yield` | Guarantee cleanup, even after an error | 5, 15 | core |
| ✅ | 17 | Error handling | Return helpful, safe errors | 11 | core |
| ✅ | 18 | Routers, structure and lifespan | Organise a growing app | 12, 16 | core |
| ✅ | 19 | How one blocking call freezes everyone | Measure and fix a blocked event loop | 13, 14 | core |
| ✅ | 20 | Threads and the full thread pool | Choose `def` or `async def`; separate CPU from I/O work | 19 | core |
| ✅ | 21 | File uploads | Accept files without filling memory | 9, 20 | optional |
| ✅ | 22 | Streaming and WebSockets | Send live or large data | 5, 19 | core |
| ✅ | 23 | Background tasks vs a job queue | Know which work may be lost in a crash | 20 | core |
| ✅ | 24 | Testing properly | Use fixtures, overrides and async tests | 15, 18 | core |

### ⬜ Checkpoint B

**Review quiz**
1. When does a value belong in the path, the query or the body?
2. Why should the model you receive differ from the model you send back?
3. What happens to other visitors during a blocking call inside `async def`?
4. Why does `yield` in a dependency help with cleanup?
5. Which jobs should never be left to a simple background task?

**Build it yourself:** a "reading list" API without a database. A visitor can add a
book, list books and mark one as finished. Include validation, separate input and
output models, clear errors, and tests. Start with the
[instructions](lessons/checkpoint_b/README.md).

## Part C: Database and SQLAlchemy

| Status | # | Title | After it, you can | Needs | Type |
|---|---|---|---|---|---|
| ✅ | 25 | Tables, keys and plain SQL | Store and find books without an ORM | 7 | core |
| ✅ | 26 | Relationships, joins and normalisation | Design tables without duplicated facts | 25 | core |
| ✅ | 27 | Engine, connection, pool, transaction | Explain how Python talks to a database | 5, 26 | core |
| ✅ | 28 | Core vs ORM, and the Session | Choose the right tool for a query | 27 | core |
| ✅ | 29 | Identity map, object states, unit of work | Predict what the Session remembers | 28 | core |
| ✅ | 30 | Autoflush, flush, commit, refresh, expiry | Know when data is sent, saved or reloaded | 29 | core |
| ✅ | 31 | Database inside FastAPI | Use one session per request | 16, 30 | core |
| ✅ | 32 | Relationships and cascades | Link objects and delete them safely | 30 | core |
| ✅ | 33 | N+1 queries and loading strategies | Turn hundreds of queries into a few | 32 | core |
| ✅ | 34 | Bulk changes and stale objects | Choose a `synchronize_session` mode | 30 | core |
| ✅ | 35 | AsyncSession | Prevent `MissingGreenlet`; use one session per task | 13, 33 | core |
| ✅ | 36 | Moving to PostgreSQL in Docker | Run a real database server locally | 31, 35 | core |
| ✅ | 37 | Alembic migrations | Change tables with a history | 36 | core |
| ✅ | 38 | ACID and isolation levels | Explain what users see during a transaction | 36 | core |
| ✅ | 39 | Two members, one last copy | Stop race conditions with either locking style | 38 | core |
| ✅ | 40 | Deadlocks and idempotency | Retry safely without double-borrowing | 39 | core |
| ✅ | 41 | Indexes and EXPLAIN ANALYZE | Find and fix a slow query | 36 | core |
| ✅ | 42 | Partial and covering indexes, and when indexes hurt | Avoid useless indexes | 41 | core |
| ✅ | 43 | Safe changes on a large live table | Migrate without freezing users | 37, 39, 42 | core |
| ✅ | 44 | Offset vs keyset pagination | Keep page 5,000 fast | 41 | core |
| ✅ | 45 | Bulk operations and large results | Handle 100,000+ rows with little memory | 34, 36 | core |
| ✅ | 46 | Pool sizing, exhaustion, timeouts | Stop the app running out of connections | 20, 36 | core |
| ✅ | 47 | Slow query logs and read replicas | Find slow queries and spread out reads | 41, 46 | optional |
| ✅ | 48 | Partitioning | Decide if a huge table should be split | 42 | optional |

### ⬜ Checkpoint C

**Review quiz**
1. What is the difference between flush and commit?
2. How can a Python object disagree with the database?
3. What is the N+1 problem, and how do you prove that you have it?
4. Two members borrow the last copy at once. Name two ways to stop a double loan.
5. Why can adding an index make an app slower?

**Build it yourself:** a "reserve this book" feature with its own migration. A member
cannot hold two active reservations for one book, even if two requests arrive at the
same moment. Prove it with a test. Start with the
[instructions](lessons/checkpoint_c/README.md).

## Part D: Middleware and security

| Status | # | Title | After it, you can | Needs | Type |
|---|---|---|---|---|---|
| ✅ | 49 | What middleware is, order, vs dependencies | Put shared logic in the right place | 14, 15 | core |
| ✅ | 50 | Request IDs, timing, two middleware styles | Compare `BaseHTTPMiddleware` with pure ASGI | 49 | core |
| ✅ | 51 | CORS, trusted hosts, headers, compression | Set safe browser rules | 49 | core |
| ✅ | 52 | Body size limits and rate limiting | Limit greedy or hostile clients | 50 | core |
| ✅ | 53 | Identity, permission, password hashing | Store passwords safely | 31 | core |
| ✅ | 54 | Sessions vs JWT | Choose a login method | 53 | core |
| ✅ | 55 | Refresh tokens and revocation | Log someone out for real | 54 | core |
| ✅ | 56 | CSRF | Protect cookie-based logins | 51, 54 | core |
| ✅ | 57 | OAuth2 scopes and roles | Separate members from librarians | 54 | core |
| ✅ | 58 | Object-level permissions | Stop one member reading another's loans | 57 | core |
| ✅ | 59 | A01 Broken Access Control, with SSRF | Find and close access holes | 58 | core |
| ✅ | 60 | A02 Security Misconfiguration | Check settings before release | 12, 51 | core |
| ✅ | 61 | A03 Software Supply Chain Failures | Check and lock packages | 1 | core |
| ✅ | 62 | A04 Cryptographic Failures | Protect stored and moving data | 53 | core |
| ✅ | 63 | A05 Injection | Prove and block SQL injection | 28 | core |
| ✅ | 64 | A06 Insecure Design | Think like an attacker before coding | 40, 58 | core |
| ✅ | 65 | A07 Authentication Failures | Defend the login against guessing | 52, 55 | core |
| ✅ | 66 | A08 Software or Data Integrity Failures | Detect tampered data | 61, 62 | core |
| ✅ | 67 | A09 Security Logging and Alerting Failures | Notice an attack without logging secrets | 50 | core |
| ✅ | 68 | A10 Mishandling of Exceptional Conditions | Fail safely | 17, 38 | core |
| ✅ | 69 | API Security Top 10 check | Cover the API risks still left | 59–68 | core |

### ⬜ Checkpoint D

**Review quiz**
1. What is the difference between "who are you?" and "may you do this?"
2. Why do we hash passwords instead of encrypting them?
3. Why is it hard to cancel a JWT before it expires?
4. A member changes the loan number in the web address. What must the API check?
5. When a permission check itself crashes, should access be allowed or refused?

**Build it yourself:** private notes on books. Only the member who wrote a note may
read, change or delete it. Write the attacker's tests first and watch them fail.
See the [instructions](lessons/checkpoint_d/README.md).

## Part E: Production and optimisation

| Status | # | Title | After it, you can | Needs | Type |
|---|---|---|---|---|---|
| ✅ | 70 | Latency, throughput, p95/p99 | Describe speed honestly | 19 | core |
| ✅ | 71 | Profiling and load testing | Find the real bottleneck | 70 | core |
| ✅ | 72 | Redis caching and invalidation | Serve repeat reads faster without stale data | 36, 71 | core |
| ✅ | 73 | Cache stampede and HTTP caching | Survive a popular cache entry expiring | 72 | optional |
| ✅ | 74 | Timeouts, retries, backoff, jitter | Handle a slow service politely | 13, 40 | core |
| ✅ | 75 | Circuit breakers, graceful shutdown | Stop one failure spreading | 18, 74 | core |
| ✅ | 76 | Structured logs and health checks | See whether the app is well | 67 | core |
| ✅ | 77 | Metrics and traces | Follow a slow request step by step | 70, 76 | core |
| ✅ | 78 | Docker images and workers | Package the app and choose a worker count | 36, 46 | core |
| ✅ | 79 | Reverse proxy and HTTPS | Put a safe front door on the app | 62, 78 | core |
| ✅ | 80 | CI/CD and zero-downtime deployment | Release automatically without an outage | 43, 75, 79 | core |
| ✅ | 81 | Services and repositories | Know when extra layers help or hurt | 24, 31 | optional |
| ✅ | 82 | Stateless apps and scaling | Choose bigger machines or more machines | 72, 78 | core |
| ✅ | 83 | Queues, monolith vs microservices | Build a real job queue; avoid splitting too early | 23, 82 | core |

### ⬜ Checkpoint E

**Review quiz**
1. Why can an average response time hide a serious problem?
2. When must a cached answer be thrown away?
3. How can retries make an outage worse, and what prevents that?
4. Why must an app be stateless before you run several copies of it?
5. What should a running app do when it is asked to stop?

**Build it yourself:** a "most borrowed books" endpoint. Measure it, cache it, and
clear the cache when a loan changes. Show a before-and-after table made from your own
measurements.
See the [instructions](lessons/checkpoint_e/README.md).

## Part F: AI engineering with FastAPI

| Status | # | Title | After it, you can | Needs | Type |
|---|---|---|---|---|---|
| ✅ | 84 | Models, tokens, embeddings, context | Explain AI basics without magic | 3 | core |
| ✅ | 85 | Serving a small ML model | Load once and keep the API responsive | 18, 20, 84 | core |
| ✅ | 86 | Batching predictions | Trade a little waiting for more throughput | 70, 85 | optional |
| ✅ | 87 | Calling an LLM safely | Use a fake or real provider with timeouts and retries | 74, 84 | core |
| ✅ | 88 | Streaming AI answers | Show words as they arrive | 22, 87 | core |
| ✅ | 89 | Structured output, tokens and cost | Check AI output and track spending | 10, 87 | core |
| ✅ | 90 | Embeddings and exact search with pgvector | Search books by meaning | 41, 84 | core |
| ✅ | 91 | Approximate vector search | Balance speed and accuracy | 90 | optional |
| ✅ | 92 | RAG: chunking, retrieval, citations | Build "Ask the Librarian" with sources | 87, 90 | core |
| ✅ | 93 | Hybrid search and reranking | Improve what the assistant finds | 91, 92 | optional |
| ✅ | 94 | Tool calling and simple agents | Let AI act within strict limits | 58, 89 | core |
| ✅ | 95 | MCP basics | Offer library tools in a standard way | 94 | optional |
| ✅ | 96 | Long AI jobs, caching and budgets | Control slow, costly work per user | 52, 72, 83, 89 | core |
| ✅ | 97 | Prompt injection and data leakage | Attack and defend our own assistant | 92, 94 | core |
| ✅ | 98 | Unsafe output and excessive agency | Treat AI output as untrusted | 94, 97 | core |
| ✅ | 99 | Evaluating and monitoring AI answers | Catch quality drops before users do | 77, 92 | core |

### ⬜ Checkpoint F

**Review quiz**
1. What is an embedding, in words a friend would understand?
2. Why must AI output be checked like any other untrusted input?
3. How does RAG help an assistant answer, and how can it still be wrong?
4. Can a carefully written prompt fully stop prompt injection? What else is needed?
5. How would you notice that a change made the answers worse?

**Build it yourself:** "Would this book suit me?" using the fake provider. Return a
checked, structured answer that names its sources, and limit each member's daily use.
Add a ten-question test set and one prompt injection test.
See the [instructions](lessons/checkpoint_f/README.md).

## Part G: Capstone

| Status | # | Title | After it, you can | Needs | Type |
|---|---|---|---|---|---|
| ✅ | 100 | Finish and load test Smart Library | State what load it can handle, with evidence | core lessons in A–F | core |
| ✅ | 101 | Full security review | Find, rank and fix weaknesses | 69, 98, 100 | core |
| ✅ | 102 | Deploy it | Run it on a host you choose | 80, 101 | core |
| ✅ | 103 | Maintenance guide | Update, back up, restore and repair it alone | 102 | core |

### ⬜ Checkpoint G

**Review quiz**
1. What load can your app handle, and what fails first beyond that?
2. Which remaining security risk worries you most, and why?
3. How do you undo a bad release?
4. How do you know that a backup really works?
5. What would you check first if the app became slow tonight?

**Build it yourself:** a maintenance drill using only your own guide. Restore a backup
into an empty database, upgrade one package safely, and fix every step that was
unclear. See the [instructions](lessons/checkpoint_g/README.md).
