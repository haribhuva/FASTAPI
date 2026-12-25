# Smart Library: FastAPI Course + Next.js Workspace

[![Python](https://img.shields.io/badge/Python-3.14-blue?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.168-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.1-D71F00?logo=sqlalchemy&logoColor=white)](https://www.sqlalchemy.org/)
[![Next.js](https://img.shields.io/badge/Next.js-16.3-000000?logo=next.js&logoColor=white)](https://nextjs.org/)
[![React](https://img.shields.io/badge/React-19.2-61DAFB?logo=react&logoColor=black)](https://react.dev)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

This repository holds two projects:

- **[`backend/`](backend)**: a step-by-step FastAPI and SQLAlchemy course for beginners. Its lessons build one real project, the **Smart Library API**, which manages books, members, loans and reviews.
- **[`frontend/`](frontend)**: an HR workspace interface with a Bento Grid design, built with Next.js. It runs on demo data.

The two are **not connected yet**. See [Current status](#current-status).

<p align="center">
  <img src="assets/FastAPI.png" alt="FastAPI banner" width="800">
</p>

## Contents

- [Current status](#current-status)
- [The course](#the-course): all topics, with links
- [Backend structure](#backend-structure): what each file does
- [Run the backend](#run-the-backend)
- [API overview](#api-overview)
- [Run the frontend](#run-the-frontend)
- [Frontend structure](#frontend-structure)
- [Tests and checks](#tests-and-checks)
- [License](#license)

## Current status

| Part | Status |
|---|---|
| Course | Complete: all 103 lessons and 7 checkpoints are written (parts A to G) |
| Smart Library API | Works, with login, roles, limits, a cache, a job queue, and an AI assistant. Four security risks are still open: see [lesson 101](backend/lessons/lesson_101_review) before you put it on the internet |
| AI answers | Work with a free pretend model. A real model needs a key and costs money. It was not tested with the real service |
| Docker and deployment | The files and guides are ready, but were not run with real Docker or on a real server yet |
| Frontend pages | Work with demo data, which is saved in your browser |
| Frontend login | Does not work with the API yet: the form sends a `username`, but the API expects an `email`. Open [`/homepage`](http://localhost:3000/homepage) directly instead |

## The course

The course is for beginners who want to understand **why** things work, and to maintain the code alone.

| | Count |
|---|---|
| Topics (one lesson each) | **103** in 7 parts |
| Written | **103** |
| Core / optional topics | 94 / 9 |
| Checkpoints (a quiz and a build-it-yourself task) | 7, one after each part |
| Words explained in the [glossary](backend/GLOSSARY.md) | 416 |

| Part | Subject | Lessons | Topics | Status |
|---|---|---|---|---|
| [A](#part-a) | Foundations | 1–7 | 7 | ✅ written |
| [B](#part-b) | FastAPI core | 8–24 | 17 | ✅ written |
| [C](#part-c) | Database and SQLAlchemy | 25–48 | 24 | ✅ written |
| [D](#part-d) | Middleware and security | 49–69 | 21 | ✅ written |
| [E](#part-e) | Production and optimisation | 70–83 | 14 | ✅ written |
| [F](#part-f) | AI engineering with FastAPI | 84–99 | 16 | ✅ written |
| [G](#part-g) | Capstone | 100–103 | 4 | ✅ written |

**Start here:** the [setup guide](backend/docs/SETUP.md), then [lesson 1](backend/lessons/lesson_01_toolbox). The [roadmap](backend/ROADMAP.md) also shows which lessons each one needs, and holds the checkpoint quizzes.

### All topics

<a id="part-a"></a>

#### Part A: Foundations (7 topics)

| # | Topic | After it, you can |
|---|---|---|
| 1 | [Your toolbox: uv, packages, error messages](backend/lessons/lesson_01_toolbox) | Run a project and find the cause of an error |
| 2 | [Git basics](backend/lessons/lesson_02_git) | Save, compare and undo work safely |
| 3 | [Functions, type hints, exceptions, first test](backend/lessons/lesson_03_functions) | Write a small function and prove it works |
| 4 | [Classes and decorators](backend/lessons/lesson_04_classes_decorators) | Explain what `@something` does |
| 5 | [Context managers and generators](backend/lessons/lesson_05_context_generators) | Clean up safely and handle data piece by piece |
| 6 | [How the internet works](backend/lessons/lesson_06_internet) | Follow a request from client to server and back |
| 7 | [JSON, status codes and REST](backend/lessons/lesson_07_json_rest) | Design clear web addresses and replies |

Then: [Checkpoint A](backend/lessons/checkpoint_a/README.md)

<a id="part-b"></a>

#### Part B: FastAPI core (17 topics)

| # | Topic | After it, you can |
|---|---|---|
| 8 | [First API and automatic docs](backend/lessons/lesson_08_first_api) | Run and test the first Smart Library API |
| 9 | [Path, query, body, header and cookie inputs](backend/lessons/lesson_09_inputs) | Choose the right place for each input |
| 10 | [Pydantic validation](backend/lessons/lesson_10_pydantic) | Reject bad data at the door |
| 11 | [Separate input and output models](backend/lessons/lesson_11_output_models) | Stop private fields leaking out |
| 12 | [Settings and secrets](backend/lessons/lesson_12_settings) | Keep passwords out of code |
| 13 | [Waiting vs working: async basics](backend/lessons/lesson_13_async_basics) | Explain `async`, `await` and the event loop |
| 14 | [Under FastAPI: a request's full journey](backend/lessons/lesson_14_request_journey) | Say what Uvicorn, ASGI, Starlette and Pydantic each do |
| 15 | [Dependency injection](backend/lessons/lesson_15_dependencies) | Share logic without copying it |
| 16 | [Dependencies with `yield`](backend/lessons/lesson_16_yield_dependencies) | Guarantee cleanup, even after an error |
| 17 | [Error handling](backend/lessons/lesson_17_errors) | Return helpful, safe errors |
| 18 | [Routers, structure and lifespan](backend/lessons/lesson_18_structure) | Organise a growing app |
| 19 | [How one blocking call freezes everyone](backend/lessons/lesson_19_blocking) | Measure and fix a blocked event loop |
| 20 | [Threads and the full thread pool](backend/lessons/lesson_20_threads) | Choose `def` or `async def`; separate CPU from I/O work |
| 21 | [File uploads](backend/lessons/lesson_21_uploads) *(optional)* | Accept files without filling memory |
| 22 | [Streaming and WebSockets](backend/lessons/lesson_22_streaming) | Send live or large data |
| 23 | [Background tasks vs a job queue](backend/lessons/lesson_23_background) | Know which work may be lost in a crash |
| 24 | [Testing properly](backend/lessons/lesson_24_testing) | Use fixtures, overrides and async tests |

Then: [Checkpoint B](backend/lessons/checkpoint_b/README.md)

<a id="part-c"></a>

#### Part C: Database and SQLAlchemy (24 topics)

| # | Topic | After it, you can |
|---|---|---|
| 25 | [Tables, keys and plain SQL](backend/lessons/lesson_25_sql) | Store and find books without an ORM |
| 26 | [Relationships, joins and normalisation](backend/lessons/lesson_26_relationships) | Design tables without duplicated facts |
| 27 | [Engine, connection, pool, transaction](backend/lessons/lesson_27_engine) | Explain how Python talks to a database |
| 28 | [Core vs ORM, and the Session](backend/lessons/lesson_28_core_orm) | Choose the right tool for a query |
| 29 | [Identity map, object states, unit of work](backend/lessons/lesson_29_identity) | Predict what the Session remembers |
| 30 | [Autoflush, flush, commit, refresh, expiry](backend/lessons/lesson_30_flush) | Know when data is sent, saved or reloaded |
| 31 | [Database inside FastAPI](backend/lessons/lesson_31_db_fastapi) | Use one session per request |
| 32 | [Relationships and cascades](backend/lessons/lesson_32_cascades) | Link objects and delete them safely |
| 33 | [N+1 queries and loading strategies](backend/lessons/lesson_33_loading) | Turn hundreds of queries into a few |
| 34 | [Bulk changes and stale objects](backend/lessons/lesson_34_bulk) | Choose a `synchronize_session` mode |
| 35 | [AsyncSession](backend/lessons/lesson_35_async) | Prevent `MissingGreenlet`; use one session per task |
| 36 | [Moving to PostgreSQL in Docker](backend/lessons/lesson_36_postgres) | Run a real database server locally |
| 37 | [Alembic migrations](backend/lessons/lesson_37_alembic) | Change tables with a history |
| 38 | [ACID and isolation levels](backend/lessons/lesson_38_isolation) | Explain what users see during a transaction |
| 39 | [Two members, one last copy](backend/lessons/lesson_39_last_copy) | Stop race conditions with either locking style |
| 40 | [Deadlocks and idempotency](backend/lessons/lesson_40_idempotency) | Retry safely without double-borrowing |
| 41 | [Indexes and EXPLAIN ANALYZE](backend/lessons/lesson_41_indexes) | Find and fix a slow query |
| 42 | [Partial and covering indexes, and when indexes hurt](backend/lessons/lesson_42_special_indexes) | Avoid useless indexes |
| 43 | [Safe changes on a large live table](backend/lessons/lesson_43_safe_changes) | Migrate without freezing users |
| 44 | [Offset vs keyset pagination](backend/lessons/lesson_44_pagination) | Keep page 5,000 fast |
| 45 | [Bulk operations and large results](backend/lessons/lesson_45_large_data) | Handle 100,000+ rows with little memory |
| 46 | [Pool sizing, exhaustion, timeouts](backend/lessons/lesson_46_pool) | Stop the app running out of connections |
| 47 | [Slow query logs and read replicas](backend/lessons/lesson_47_slow_queries) *(optional)* | Find slow queries and spread out reads |
| 48 | [Partitioning](backend/lessons/lesson_48_partitioning) *(optional)* | Decide if a huge table should be split |

Then: [Checkpoint C](backend/lessons/checkpoint_c/README.md)

<a id="part-d"></a>

#### Part D: Middleware and security (21 topics)

| # | Topic | After it, you can |
|---|---|---|
| 49 | [What middleware is, order, vs dependencies](backend/lessons/lesson_49_middleware) | Put shared logic in the right place |
| 50 | [Request IDs, timing, two middleware styles](backend/lessons/lesson_50_request_ids) | Compare `BaseHTTPMiddleware` with pure ASGI |
| 51 | [CORS, trusted hosts, headers, compression](backend/lessons/lesson_51_browser_rules) | Set safe browser rules |
| 52 | [Body size limits and rate limiting](backend/lessons/lesson_52_limits) | Limit greedy or hostile clients |
| 53 | [Identity, permission, password hashing](backend/lessons/lesson_53_passwords) | Store passwords safely |
| 54 | [Sessions vs JWT](backend/lessons/lesson_54_sessions_jwt) | Choose a login method |
| 55 | [Refresh tokens and revocation](backend/lessons/lesson_55_refresh) | Log someone out for real |
| 56 | [CSRF](backend/lessons/lesson_56_csrf) | Protect cookie-based logins |
| 57 | [OAuth2 scopes and roles](backend/lessons/lesson_57_roles_scopes) | Separate members from librarians |
| 58 | [Object-level permissions](backend/lessons/lesson_58_objects) | Stop one member reading another's loans |
| 59 | [A01 Broken Access Control, with SSRF](backend/lessons/lesson_59_access_ssrf) | Find and close access holes |
| 60 | [A02 Security Misconfiguration](backend/lessons/lesson_60_misconfiguration) | Check settings before release |
| 61 | [A03 Software Supply Chain Failures](backend/lessons/lesson_61_supply_chain) | Check and lock packages |
| 62 | [A04 Cryptographic Failures](backend/lessons/lesson_62_crypto) | Protect stored and moving data |
| 63 | [A05 Injection](backend/lessons/lesson_63_injection) | Prove and block SQL injection |
| 64 | [A06 Insecure Design](backend/lessons/lesson_64_insecure_design) | Think like an attacker before coding |
| 65 | [A07 Authentication Failures](backend/lessons/lesson_65_login_guessing) | Defend the login against guessing |
| 66 | [A08 Software or Data Integrity Failures](backend/lessons/lesson_66_integrity) | Detect tampered data |
| 67 | [A09 Security Logging and Alerting Failures](backend/lessons/lesson_67_security_logs) | Notice an attack without logging secrets |
| 68 | [A10 Mishandling of Exceptional Conditions](backend/lessons/lesson_68_fail_safely) | Fail safely |
| 69 | [API Security Top 10 check](backend/lessons/lesson_69_api_top10) | Cover the API risks still left |

Then: [Checkpoint D](backend/lessons/checkpoint_d/README.md)

<a id="part-e"></a>

#### Part E: Production and optimisation (14 topics)

| # | Topic | After it, you can |
|---|---|---|
| 70 | [Latency, throughput, p95/p99](backend/lessons/lesson_70_latency) | Describe speed honestly |
| 71 | [Profiling and load testing](backend/lessons/lesson_71_profiling) | Find the real bottleneck |
| 72 | [Redis caching and invalidation](backend/lessons/lesson_72_redis) | Serve repeat reads faster without stale data |
| 73 | [Cache stampede and HTTP caching](backend/lessons/lesson_73_stampede) *(optional)* | Survive a popular cache entry expiring |
| 74 | [Timeouts, retries, backoff, jitter](backend/lessons/lesson_74_retries) | Handle a slow service politely |
| 75 | [Circuit breakers, graceful shutdown](backend/lessons/lesson_75_breaker) | Stop one failure spreading |
| 76 | [Structured logs and health checks](backend/lessons/lesson_76_logs_health) | See whether the app is well |
| 77 | [Metrics and traces](backend/lessons/lesson_77_metrics) | Follow a slow request step by step |
| 78 | [Docker images and workers](backend/lessons/lesson_78_docker) | Package the app and choose a worker count |
| 79 | [Reverse proxy and HTTPS](backend/lessons/lesson_79_proxy) | Put a safe front door on the app |
| 80 | [CI/CD and zero-downtime deployment](backend/lessons/lesson_80_release) | Release automatically without an outage |
| 81 | [Services and repositories](backend/lessons/lesson_81_layers) *(optional)* | Know when extra layers help or hurt |
| 82 | [Stateless apps and scaling](backend/lessons/lesson_82_scaling) | Choose bigger machines or more machines |
| 83 | [Queues, monolith vs microservices](backend/lessons/lesson_83_queues) | Build a real job queue; avoid splitting too early |

Then: [Checkpoint E](backend/lessons/checkpoint_e/README.md)

<a id="part-f"></a>

#### Part F: AI engineering with FastAPI (16 topics)

| # | Topic | After it, you can |
|---|---|---|
| 84 | [Models, tokens, embeddings, context](backend/lessons/lesson_84_ai_basics) | Explain AI basics without magic |
| 85 | [Serving a small ML model](backend/lessons/lesson_85_serving_ml) | Load once and keep the API responsive |
| 86 | [Batching predictions](backend/lessons/lesson_86_batching) *(optional)* | Trade a little waiting for more throughput |
| 87 | [Calling an LLM safely](backend/lessons/lesson_87_calling_llm) | Use a fake or real provider with timeouts and retries |
| 88 | [Streaming AI answers](backend/lessons/lesson_88_streaming_ai) | Show words as they arrive |
| 89 | [Structured output, tokens and cost](backend/lessons/lesson_89_structured) | Check AI output and track spending |
| 90 | [Embeddings and exact search with pgvector](backend/lessons/lesson_90_embeddings) | Search books by meaning |
| 91 | [Approximate vector search](backend/lessons/lesson_91_approximate) *(optional)* | Balance speed and accuracy |
| 92 | [RAG: chunking, retrieval, citations](backend/lessons/lesson_92_rag) | Build "Ask the Librarian" with sources |
| 93 | [Hybrid search and reranking](backend/lessons/lesson_93_hybrid) *(optional)* | Improve what the assistant finds |
| 94 | [Tool calling and simple agents](backend/lessons/lesson_94_tools) | Let AI act within strict limits |
| 95 | [MCP basics](backend/lessons/lesson_95_mcp) *(optional)* | Offer library tools in a standard way |
| 96 | [Long AI jobs, caching and budgets](backend/lessons/lesson_96_budgets) | Control slow, costly work per user |
| 97 | [Prompt injection and data leakage](backend/lessons/lesson_97_injection) | Attack and defend our own assistant |
| 98 | [Unsafe output and excessive agency](backend/lessons/lesson_98_agency) | Treat AI output as untrusted |
| 99 | [Evaluating and monitoring AI answers](backend/lessons/lesson_99_evaluation) | Catch quality drops before users do |

Then: [Checkpoint F](backend/lessons/checkpoint_f/README.md)

<a id="part-g"></a>

#### Part G: Capstone (4 topics)

| # | Topic | After it, you can |
|---|---|---|
| 100 | [Finish and load test Smart Library](backend/lessons/lesson_100_load_test) | State what load it can handle, with evidence |
| 101 | [Full security review](backend/lessons/lesson_101_review) | Find, rank and fix weaknesses |
| 102 | [Deploy it](backend/lessons/lesson_102_deploy) | Run it on a host you choose |
| 103 | [Maintenance guide](backend/lessons/lesson_103_maintenance) | Update, back up, restore and repair it alone |

Then: [Checkpoint G](backend/lessons/checkpoint_g/README.md)

### What is inside a lesson folder

| File | Purpose |
|---|---|
| `README.md` | The explanation. Read this first |
| `step1_works.py` | The smallest version that works |
| `step2_breaks.py` | Broken **on purpose**, to show what goes wrong. Never copy it into a real project |
| `step3_better.py` | The cause is fixed |
| `measure.py` | Measures the difference (in most lessons) |
| `library.py`, `models.py`, `web.py` | Code that the steps share (in some lessons) |
| `test_lesson.py` | Tests for the lesson |
| `EXERCISES.md` | Tasks for you |
| `SOLUTIONS.md` | The answers. Open it last |

A few lessons have one or two extra files, which their README explains.

## Backend structure

```text
backend/
├── app/                 # the Smart Library API and its tests
├── lessons/             # one folder for each lesson, and the checkpoints
├── migrations/          # the history of the database tables
│   ├── env.py           # tells Alembic which database and models to use
│   ├── script.py.mako   # the template for new migrations
│   └── versions/        # the migrations, in order
├── deploy/
│   ├── release.sh       # a new version without a break
│   ├── backup.sh        # writes the database into a file
│   ├── restore.sh       # loads such a file into a new database
│   ├── check_server.py  # looks at your server from outside
│   └── github-checks.yml # checks for GitHub Actions. Not active yet
├── docs/
│   ├── SETUP.md         # how to prepare your computer
│   ├── DEPLOY.md        # how to put the library on a server
│   ├── MAINTENANCE.md   # backups, updates, and what to do on a bad day
│   └── COURSE_RULES.md  # how the lessons are written
├── ROADMAP.md           # all lessons, quizzes and progress
├── GLOSSARY.md          # the meaning of new words
├── CLAUDE.md            # short rules for the AI assistant
├── pyproject.toml       # the packages, and the settings of the tools
├── uv.lock              # the exact version of every package
├── .python-version      # the Python version for uv
├── alembic.ini          # the settings of Alembic
├── compose.yaml         # PostgreSQL, Redis, the app and the worker in Docker
├── compose.internet.yaml # what is different on a real server
├── Dockerfile           # how the box of the app is built
├── Caddyfile            # the front door with HTTPS
├── .dockerignore        # what never goes into the box
├── .env.example         # example settings, without real secrets
└── .gitignore           # what Git must not save
```

### How a request travels

```mermaid
flowchart TD
    V[Visitor] --> M["Middleware (main.py)"]
    M --> R["Route (books, loans, login, ask, ...)"]
    R --> S["Session (database.py)"]
    R -.-> C[(Redis: cache and limits)]
    R -.-> A["AI model (llm.py)"]
    S --> T["Tables (models.py)"]
    T --> D[(SQLite or PostgreSQL)]
    W["Worker (worker.py)"] --> S
```

The answer travels back the same way. A request meets the middleware in this order:

1. `RequestFacts`: gives it a number, and measures its time
2. `SafeHeaders`: adds careful headers to the answer
3. `TrustedHostMiddleware`: refuses unknown host names
4. `CORSMiddleware`: decides which websites may use the API from a browser
5. `RateLimit`: refuses visitors who send too much
6. `OnlyOurPages`: refuses forged requests from other websites
7. `GZipMiddleware`: compresses large answers

### Files in `backend/app/`

**Start and settings**

| File | What it does |
|---|---|
| [`main.py`](backend/app/main.py) | The entry point. Makes the app, adds the middleware and joins all routes |
| [`settings.py`](backend/app/settings.py) | Reads the settings from `.env`, and refuses dangerous ones in production |

**Routes**

| File | What it does |
|---|---|
| [`books.py`](backend/app/books.py) | List, show, add, change and delete books |
| [`members.py`](backend/app/members.py) | Join the library, and show a member |
| [`loans.py`](backend/app/loans.py) | Lend books and bring them back, safely when many people ask at once |
| [`reviews.py`](backend/app/reviews.py) | Read, write and delete reviews of a book |
| [`ask.py`](backend/app/ask.py) | "Ask the Librarian": answers with sources |
| [`assistant.py`](backend/app/assistant.py) | An assistant with three tools. It changes nothing |
| [`health.py`](backend/app/health.py) | Tells a machine whether the app is well |
| [`login.py`](backend/app/login.py) | Login, logout, sessions, changing the password, and the rules "logged in" and "librarian" |

**Database**

| File | What it does |
|---|---|
| [`database.py`](backend/app/database.py) | The one engine of the app, and a session for each request |
| [`models.py`](backend/app/models.py) | The tables, as Python classes |
| [`migrate.py`](backend/app/migrate.py) | Runs the migrations from Python, for tests and lessons |
| [`practice_database.py`](backend/app/practice_database.py) | Makes empty PostgreSQL databases for lessons and tests |

**Security and protection**

| File | What it does |
|---|---|
| [`passwords.py`](backend/app/passwords.py) | Keeps passwords as slow, salted hashes |
| [`browser_rules.py`](backend/app/browser_rules.py) | Safe headers, and protection against forged requests (CSRF) |
| [`limits.py`](backend/app/limits.py) | Limits the number of requests, and of password guesses |
| [`security_log.py`](backend/app/security_log.py) | Records security events such as wrong logins, and raises an alarm |

**AI**

| File | What it does |
|---|---|
| [`llm.py`](backend/app/llm.py) | Asks a language model, with a time limit and a fuse |
| [`fake_llm.py`](backend/app/fake_llm.py) | The pretend model: free, and always the same |
| [`pretend_claude.py`](backend/app/pretend_claude.py) | A pretend server of the provider, for tests |
| [`meaning.py`](backend/app/meaning.py) | Turns texts into numbers for their meaning |
| [`passages.py`](backend/app/passages.py) | Cuts texts into passages, and finds the nearest |
| [`read_books.py`](backend/app/read_books.py) | Makes the passages of all books |
| [`summaries.py`](backend/app/summaries.py) | Sums up the reviews of a book |
| [`ai_budget.py`](backend/app/ai_budget.py) | How much money the AI may spend in a day |
| [`ai_text.py`](backend/app/ai_text.py) | Puts foreign texts into boxes, and removes links from answers |
| [`check_answers.py`](backend/app/check_answers.py) | An exam for the assistant, with [`ask_questions.json`](backend/app/ask_questions.json) |

**Speed and background work**

| File | What it does |
|---|---|
| [`cache.py`](backend/app/cache.py) | Remembers expensive answers in Redis |
| [`once.py`](backend/app/once.py) | Makes a thing only once, also with many threads |
| [`breaker.py`](backend/app/breaker.py) | Stops asking a helper that does not answer |
| [`jobs.py`](backend/app/jobs.py) | Work for later, written down in the database |
| [`worker.py`](backend/app/worker.py) | A program of its own that does these jobs |
| [`clean_up.py`](backend/app/clean_up.py) | Deletes old rows that nobody needs any more |
| [`practice_redis.py`](backend/app/practice_redis.py) | A corner of Redis for lessons and tests |

**Errors, logs and metrics**

| File | What it does |
|---|---|
| [`errors.py`](backend/app/errors.py) | The app's own errors, and the answers that visitors see |
| [`request_facts.py`](backend/app/request_facts.py) | A number, a time and a log line for each request |
| [`slow_questions.py`](backend/app/slow_questions.py) | A log line for each slow database query |
| [`metrics.py`](backend/app/metrics.py) | Numbers about all visits, for Prometheus |

**Commands**

| File | What it does |
|---|---|
| [`add_examples.py`](backend/app/add_examples.py) | Adds three example books, if there are none |
| [`make_librarian.py`](backend/app/make_librarian.py) | Makes a member a librarian, or takes the right away |
| [`load_test.py`](backend/app/load_test.py) | Sends many visitors to your own app, and shows how long they wait |

**Tests**

| File | What it does |
|---|---|
| [`conftest.py`](backend/app/conftest.py) | Shared test fixtures: each test gets its own database |
| [`test_main.py`](backend/app/test_main.py) | The API in general |
| [`test_database.py`](backend/app/test_database.py) | The database itself |
| [`test_migrations.py`](backend/app/test_migrations.py) | The migrations build exactly the tables in `models.py` |
| [`test_loans.py`](backend/app/test_loans.py) | Lending, reviewing and deleting books |
| [`test_races.py`](backend/app/test_races.py) | Many members at the same moment |
| [`test_login.py`](backend/app/test_login.py) | Login, logout and sessions |
| [`test_permissions.py`](backend/app/test_permissions.py) | Who may use each route |
| [`test_protection.py`](backend/app/test_protection.py) | Browser rules and limits |
| [`test_security_log.py`](backend/app/test_security_log.py) | No secrets in the log, and alarms when needed |
| [`test_errors.py`](backend/app/test_errors.py) | The errors that visitors see |
| [`test_request_facts.py`](backend/app/test_request_facts.py) | Request numbers and the log of visits |
| [`test_slow_questions.py`](backend/app/test_slow_questions.py) | The log of slow queries |
| [`test_settings.py`](backend/app/test_settings.py) | The settings |
| [`test_health.py`](backend/app/test_health.py) | Health checks, metrics and logs for machines |
| [`test_cache.py`](backend/app/test_cache.py) | The cache |
| [`test_shared_limits.py`](backend/app/test_shared_limits.py) | Several copies of the app count together |
| [`test_breaker.py`](backend/app/test_breaker.py) | The breaker |
| [`test_once.py`](backend/app/test_once.py) | Things that are made only once |
| [`test_jobs.py`](backend/app/test_jobs.py) | No job is lost, and none is done twice at once |
| [`test_clean_up.py`](backend/app/test_clean_up.py) | Old rows go, and everything else stays |
| [`test_llm.py`](backend/app/test_llm.py) | A model that is slow, broken or wrong |
| [`test_ask.py`](backend/app/test_ask.py) | Answers need a source |
| [`test_assistant.py`](backend/app/test_assistant.py) | The assistant can change nothing |
| [`test_passages.py`](backend/app/test_passages.py) | Books are found by what they are about |
| [`test_ai_budget.py`](backend/app/test_ai_budget.py) | The money has an end |
| [`test_review_findings.py`](backend/app/test_review_findings.py) | The holes that the security review found |

### Database tables

All of them are in [`models.py`](backend/app/models.py).

| Table | Class | What it holds |
|---|---|---|
| `books` | `Book` | Title, author, pages and number of copies |
| `members` | `Member` | Name, email, password hash, and whether they are a librarian |
| `loans` | `Loan` | Who has which book, and until when |
| `reviews` | `Review` | Stars and a comment. One for each member and book |
| `login_sessions` | `LoginSession` | Who is logged in. It keeps only a fingerprint of the token |
| `lending_keys` | `LendingKey` | Keys of earlier lending requests, so that a repeated request never lends twice |
| `jobs` | `Job` | Work that the worker does later |
| `passages` | `Passage` | Pieces of the texts about books, with numbers for their meaning |
| `review_summaries` | `ReviewSummary` | What readers think of a book, summed up by the AI |
| `ai_spending` | `AiSpending` | What the AI has cost on each day |

### Migrations

| File | What it does |
|---|---|
| [`0001_first_tables.py`](backend/migrations/versions/0001_first_tables.py) | The first tables |
| [`0002_lending_keys.py`](backend/migrations/versions/0002_lending_keys.py) | The table for lending keys |
| [`0003_indexes_for_foreign_keys.py`](backend/migrations/versions/0003_indexes_for_foreign_keys.py) | Indexes for the foreign keys |
| [`0004_passwords_and_logins.py`](backend/migrations/versions/0004_passwords_and_logins.py) | Passwords, librarians and login sessions |
| [`0005_jobs.py`](backend/migrations/versions/0005_jobs.py) | The table for jobs |
| [`0006_ai.py`](backend/migrations/versions/0006_ai.py) | The tables for the AI |
| [`0007_search_in_titles.py`](backend/migrations/versions/0007_search_in_titles.py) | An index for the search in titles |

## Run the backend

You need [Git](https://git-scm.com/) and [uv](https://docs.astral.sh/uv/getting-started/installation/). The project uses Python 3.14.

```bash
git clone https://github.com/haribhuva/FASTAPI.git
cd FASTAPI/backend
uv sync                             # install the exact locked packages
uv run alembic upgrade head         # create the tables
uv run python -m app.add_examples   # add three example books
uv run uvicorn app.main:app --reload --no-proxy-headers --no-access-log
```

Then open the interactive documentation at <http://127.0.0.1:8000/docs>.

Without any settings, the app keeps its data in a SQLite file, `backend/library.db`.

### Use PostgreSQL and Redis instead

You also need [Docker](https://docs.docker.com/get-started/get-docker/). In `backend/`, copy the example settings:

```bash
cp .env.example .env
```

Choose your own `LIBRARY_DATABASE_PASSWORD` in `.env`, and then start both:

```bash
docker compose up --detach --wait
```

Now run the `alembic`, `add_examples` and `uvicorn` commands from above again. Git ignores `.env`, so your password stays on your computer.

Two more things are optional. The app also works without them:

```bash
uv run python -m app.read_books   # prepare the books for the search by meaning
uv run python -m app.worker       # do the jobs in the background, in a second window
```

### Become a librarian

Changing books needs a librarian. Join with `POST /members` in `/docs`, and then run this in `backend/`:

```bash
uv run python -m app.make_librarian your@email.example
```

It shows the number and the name of this member. Type `yes`, and then log in with `POST /login` on the same page.

### Put it on a server

Follow the [deploy guide](backend/docs/DEPLOY.md). Afterwards, the [maintenance guide](backend/docs/MAINTENANCE.md) shows how to back it up, update it and repair it.

## API overview

| Address | Methods | Who may use it |
|---|---|---|
| `/books`, `/books/{book_id}` | `GET` | everybody |
| `/books`, `/books/{book_id}` | `POST`, `PUT`, `DELETE` | librarians |
| `/books/{book_id}/reviews` | `GET` | everybody |
| `/books/{book_id}/reviews` | `POST` | members |
| `/books/{book_id}/reviews/{member_id}` | `DELETE` | the member who wrote it, and librarians |
| `/books/best`, `/books/by-meaning`, `/books/{book_id}/reviews/summary` | `GET` | everybody |
| `/ask`, `/ask/stream`, `/assistant` | `POST` | members |
| `/me/ai-budget` | `GET` | members |
| `/health/live`, `/health/ready` | `GET` | everybody, but not from outside on a real server |
| `/members` | `POST` | everybody |
| `/members/{member_id}` | `GET` | librarians |
| `/loans` | `GET`, `POST` | members for themselves, librarians for everybody |
| `/loans/{loan_id}` | `DELETE` | librarians |
| `/login`, `/logout` | `POST` | everybody |
| `/me` | `GET` | members |
| `/me/password` | `PUT` | members |
| `/me/sessions` | `DELETE` | members |

"Members" means anybody who is logged in. The [app's own README](backend/app/README.md) explains each file.

## Run the frontend

You need [Node.js](https://nodejs.org/) 20.9 or newer. From the project root:

```bash
cd frontend
npm ci
npm run dev
```

Then open <http://localhost:3000/homepage>.

| Page | Address |
|---|---|
| Home | `/homepage` |
| Admin | `/admin` |
| Employees | `/employees`, `/employees/new` |
| Requests | `/requests` |
| Calendar | `/calendar` |
| Settings | `/settings` |

## Frontend structure

```text
frontend/
├── app/                      # pages (Next.js App Router)
│   └── api/login/route.ts    # passes a login on to the backend
├── components/
│   ├── bento/                # the Bento Grid design: shell, charts, forms
│   └── ui/                   # shared card component
├── lib/
│   ├── workspace-context.tsx # the state of the workspace, saved in the browser
│   ├── seed-data.ts          # the demo data
│   ├── types.ts              # TypeScript types
│   ├── api.ts                # sends the login form
│   └── utils.ts              # dates, initials, CSV export
└── public/                   # images and icons
```

The folder [`assets/`](assets) in the project root holds the banner of this page and a reference book.

## Tests and checks

In `backend/`:

```bash
uv run pytest app        # test the Smart Library API
uv run pytest            # test the app and all lessons (takes several minutes, and many need PostgreSQL and Redis)
uv run ruff check .      # look for mistakes
```

In `frontend/`:

```bash
npm run lint
npm run build
```

## License

The code is available under the [MIT License](LICENSE).

Made by [haribhuva](https://github.com/haribhuva).
