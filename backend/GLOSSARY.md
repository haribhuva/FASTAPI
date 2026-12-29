# Glossary

A plain-language dictionary. Each lesson adds its new words here, in alphabetical order.

| Word | Plain meaning | First used |
|---|---|---|
| .dockerignore | A list of files that never go into an image. | Lesson 78 |
| .gitignore | A list of file names that Git should ignore. | Lesson 2 |
| 304 Not Modified | The answer "you have the newest version already". It has no body. | Lesson 73 |
| 401 Unauthorized | The status for a visitor whom we do not know. They must log in. | Lesson 53 |
| 403 Forbidden | The status for somebody whom we know, but who may not do this. | Lesson 53 |
| 429 Too Many Requests | The status for a visitor who sends too much. `Retry-After` says how long to wait. | Lesson 52 |
| Access token | A short-lived token for every request. | Lesson 55 |
| ACID | The four promises of a database: all or nothing, the rules hold, no disturbance, and it survives. | Lesson 38 |
| Agent | A program in which a model chooses its own next step, again and again. | Lesson 94 |
| Alarm | A message to a person when an event comes too often. | Lesson 67 |
| Alembic | The program that runs migrations, and remembers how far each database has come. | Lesson 37 |
| Allow list | A list of what may pass. Everything else is refused or hidden. | Lesson 11 |
| Allow-list | A list of what is allowed. Everything else is refused. | Lesson 63 |
| Amdahl's law | A repair can never save more time than the part needed before. | Lesson 71 |
| API | The set of requests that a program accepts from other programs. | Lesson 7 |
| API key | A password that one program uses with another program's service. | Lesson 12 |
| Approximate search | A search that is very fast, and may miss a few of the best answers. | Lesson 91 |
| Argon2 | A slow hash that was made for passwords. | Lesson 53 |
| ASGI | An agreement about how a Python web server and an app talk to each other. | Lesson 14 |
| Assert | A line in a test that says "this must be true". | Lesson 3 |
| `async def` | Makes a function that can pause while it waits. | Lesson 13 |
| AsyncSession | A Session for `async def` code. Everything that asks the database needs `await`. | Lesson 35 |
| At least once | A queue promises that each job is done, but perhaps twice. | Lesson 83 |
| Attribute | One fact that belongs to an object, such as a name. | Lesson 4 |
| Authentication | The answer to the question: who are you? | Lesson 53 |
| Authorization | The answer to the question: may you do this? | Lesson 53 |
| Autoflush | The Session sends your changes by itself before it asks a question. | Lesson 30 |
| Autogenerate | Alembic compares the models with the tables, and suggests a migration. | Lesson 37 |
| `await` | Wait for this. If it is not ready, others may have a turn. | Lesson 13 |
| Backfill | Filling a new column for the old rows, in small batches. | Lesson 43 |
| Background task | Work that the app does after the answer. After a crash, it is lost. | Lesson 23 |
| Backoff | Waiting longer after each failed try. | Lesson 74 |
| Backup | A copy of the data, from another time and in another place. | Lesson 103 |
| Batching | Doing several pieces of work together, because that is quicker for each one. | Lesson 86 |
| Blocking call | A call that keeps the turn while it waits, so nobody else can continue. | Lesson 19 |
| Blue-green release | Start all copies of the new version beside the old ones, and then move the visitors. | Lesson 80 |
| Body | The main data inside a request or a response. | Lesson 6 |
| BOLA | Broken Object Level Authorization: the app forgets to ask whether a thing belongs to the visitor. | Lesson 58 |
| `bool` | Python's type for `True` or `False`. | Lesson 11 |
| Bottleneck | The slowest part, which decides how fast the whole is. | Lesson 71 |
| Bound parameter | A gap in an SQL command. The value travels beside it, and never becomes a command. | Lesson 63 |
| Budget | A limit for the money that may be spent in a day. | Lesson 96 |
| Bug | A mistake in a program. | Lesson 1 |
| Bulk change | One command that changes many rows, without loading them as objects. | Lesson 34 |
| Byte | A small number, from 0 to 255. Networks and files carry bytes. | Lesson 6 |
| Cache | A copy of an answer, kept close by, so that it need not be made again. | Lesson 72 |
| Cache stampede | A popular entry runs out, and all visitors make it anew at the same time. | Lesson 73 |
| `Cache-Control` | A header that says who may keep an answer, and for how long. | Lesson 73 |
| Caddy | A reverse proxy that gets its certificates by itself. | Lesson 79 |
| Call | Using a function. | Lesson 3 |
| Canary release | At first, only a few visitors get the new version. | Lesson 80 |
| Cartesian product | Every row of one list next to every row of another. | Lesson 33 |
| Cascade | Passing an action, such as deleting, on from a parent to its children. | Lesson 32 |
| CD | Continuous delivery or deployment: a machine also puts the new version in place. | Lesson 80 |
| Certificate | A proof that a key belongs to a domain. | Lesson 79 |
| Chunk | Another word for passage. | Lesson 92 |
| CI | Continuous integration: a machine checks each change. | Lesson 80 |
| Circuit breaker | After several failures, nobody asks the sick service for a while. | Lesson 75 |
| Circular import | Two files need each other, so Python cannot finish reading either of them. | Lesson 18 |
| Citation | The place in an answer that says where a fact comes from. | Lesson 92 |
| Claim | One fact in a JWT, such as `sub` or `exp`. | Lesson 54 |
| Class | A description of what every object of one kind has. The blank form. | Lesson 4 |
| Client | The side that asks. | Lesson 6 |
| Column | One kind of fact in a table, such as the title. | Lesson 25 |
| Commit (database) | "This is final, keep it." Without it, a change is lost. | Lesson 25 |
| Compose | The part of Docker that reads a file with a description, and starts the containers in it. | Lesson 36 |
| Compression | Packing data so that it becomes smaller on its way. | Lesson 51 |
| `conftest.py` | A file that pytest reads by itself. Its fixtures work in the whole folder. | Lesson 24 |
| Connection | An open line between two programs, used to exchange messages. | Lesson 6 |
| Connection pool | Open connections that are lent out, and used again and again. | Lesson 27 |
| Constraint | A rule inside a table, such as `NOT NULL` or `UNIQUE`. It holds for every program. | Lesson 25 |
| Container | A running box, made from an image. | Lesson 36 |
| Context manager | Something used with `with`. It does a clean-up step at the end, even after a crash. | Lesson 5 |
| Context window | How many tokens a model can look at in one question, its answer included. | Lesson 84 |
| ContextVar | A variable that has its own value for each request, even if many run at once. | Lesson 50 |
| Cookie | A small text that a server gives to a browser, which sends it back later. | Lesson 9 |
| Coordinated omission | A load test that waits for slow answers, and so counts too few of them. | Lesson 70 |
| COPY | PostgreSQL's own command for bringing in large amounts of rows. | Lesson 45 |
| Core | A part of the processor that can do one job at a time. | Lesson 20 |
| Core (SQLAlchemy) | The lower layer of SQLAlchemy. It builds SQL, and gives rows. | Lesson 28 |
| Coroutine | A job made by calling an `async def` function. It has not started yet. | Lesson 13 |
| CORS | The agreement by which a server allows websites from other origins to read its answers in a browser. | Lesson 51 |
| Cosine similarity | A number that tells whether two vectors point in the same direction. 1 is the same direction. | Lesson 84 |
| Counter | A metric that only goes up. | Lesson 77 |
| Covering index | An index that holds the whole answer, so the table is not needed. | Lesson 42 |
| CPU work | Calculating. The processor is busy the whole time. | Lesson 20 |
| Credential stuffing | Trying stolen pairs of email and password from another website. | Lesson 65 |
| Cron | The clock of Linux that starts programs at fixed times. | Lesson 103 |
| Cross-site scripting (XSS) | A stranger brings their own program into your page, and it runs in the browser of the visitor. | Lesson 98 |
| CSRF | A foreign website sends a request in the name of a visitor who is logged in. | Lesson 56 |
| Cursor | A bookmark in a long list. It says where to go on. | Lesson 44 |
| Database | A program that keeps facts safely, finds them, and changes them one by one. | Lesson 25 |
| Dataclass | A class where Python writes the starting code for you. | Lesson 4 |
| Deadlock | Two or more wait for each other in a circle, so nobody can go on. | Lesson 40 |
| Debug mode | A way of running that shows extra private details, to help find mistakes. | Lesson 12 |
| Decorator | A function that takes another function or class and does something with it. Written with `@`. | Lesson 4 |
| Default value | The value used when none is given. | Lesson 9 |
| Denormalisation | Keeping a copy of a fact on purpose, to read faster. | Lesson 26 |
| Dependency | A package that your project, or another package, needs in order to work. | Lesson 1 |
| Dependency injection | A function says what it needs, and somebody else hands it over. | Lesson 15 |
| `dependency_overrides` | A dictionary that replaces a dependency, for example in a test. | Lesson 15 |
| `Depends` | Tells FastAPI to call a function first, and to hand over its answer. | Lesson 15 |
| Deploy | To put an app where its visitors can reach it. | Lesson 102 |
| Deque | A list that is quick at both ends. | Lesson 67 |
| Detached object | An object whose Session is closed. Its changes are not saved. | Lesson 29 |
| Development | Your own computer, where you write the app. | Lesson 12 |
| Dictionary (`dict`) | Values with labels. You use the label to get the value. | Lesson 3 |
| DNS | The system that turns a name into an IP address. | Lesson 6 |
| Docker | A tool that runs a program in a closed box, with everything that it needs. | Lesson 36 |
| Dockerfile | The recipe for an image. | Lesson 78 |
| Driver | The package that talks to one kind of database. | Lesson 27 |
| Eager loading | Fetching linked things in advance, with the first question. | Lesson 33 |
| Embedder | A program that turns texts into embeddings. | Lesson 90 |
| Embedding | A list of numbers that stands for the meaning of a text. | Lesson 84 |
| Encryption | Hiding a text with a key, so that only somebody with the key can read it again. | Lesson 62 |
| Engine | SQLAlchemy's entrance to a database. It knows the address, and owns the pool. | Lesson 27 |
| Environment variable | A named piece of text that a program receives when it starts. | Lesson 12 |
| ETag | A fingerprint of an answer. The browser asks: "has it changed?" | Lesson 73 |
| Evaluation set | A fixed list of questions with what a good answer needs. | Lesson 99 |
| Event loop | The part of Python that gives each waiting job its turn. | Lesson 13 |
| Exact search | A search that compares with every row, and misses nothing. | Lesson 90 |
| Exception | Python's way of saying "I cannot continue normally". | Lesson 3 |
| Exception handler | A function that turns an exception into an answer for the visitor. | Lesson 17 |
| Excessive agency | A model can do more than it needs, or nobody asks a person. | Lesson 98 |
| Expand and contract | Add the new thing first, move the data and the code, and remove the old thing last. | Lesson 43 |
| Expired object | An object whose values are marked as old. They are read again when you use them. | Lesson 30 |
| EXPLAIN ANALYZE | Runs a question, and shows how the database found the answer. | Lesson 41 |
| Extension (PostgreSQL) | An extra part of PostgreSQL that you switch on for each database. | Lesson 47 |
| Fail closed | If a check cannot be made, the answer is no. | Lesson 68 |
| FastAPI | The framework we use to build APIs. | Lesson 8 |
| Field | One named value inside a model, such as `title`. | Lesson 10 |
| Firewall | A guard that decides which ports of a computer can be reached from outside. | Lesson 102 |
| Fixture | A function that prepares something for a test, and tidies up afterwards. | Lesson 24 |
| Flush | The Session sends its changes to the database. They are not final yet. | Lesson 30 |
| Foreign key | A column that holds the primary key of a row in another table. | Lesson 26 |
| Framework | Code that does the common work and calls your functions at the right moment. | Lesson 8 |
| Function | A named rule. You give it something and it gives back an answer. | Lesson 3 |
| Future | A receipt for an answer that comes later. | Lesson 20 |
| Generator | A function that hands over values one at a time with `yield`. | Lesson 5 |
| GIL | A rule inside normal Python: only one thread of a program runs Python code at a time. | Lesson 20 |
| GIN index | An index that knows for each word in which rows it stands. | Lesson 93 |
| GitHub | A website that stores Git repositories. | Lesson 2 |
| GitHub Actions | The machines of GitHub that run our checks. | Lesson 80 |
| Graceful degradation | If a helper fails, the app goes on with a little less. | Lesson 75 |
| Graceful shutdown | Take no new visitors, finish the old ones, then stop. | Lesson 75 |
| Greenlet | A small helper with which SQLAlchemy can stop in the middle of normal code and wait. | Lesson 35 |
| Hallucination | Something that a model has invented, and that sounds right. | Lesson 84 |
| Hash | A calculation that turns any text into a value of fixed length. It cannot be calculated back. | Lesson 53 |
| HEAD | Git's name for the commit you are on now. | Lesson 2 |
| Header | A labelled fact about a request or a response. | Lesson 6 |
| Health check | An address where a machine asks whether the app is well. | Lesson 76 |
| Helper thread | A second line of work beside the event loop. FastAPI runs normal `def` functions there. | Lesson 14 |
| Histogram | A metric that counts values in groups, such as "up to 0.1 s". | Lesson 77 |
| Hit and miss | The answer was in the cache, or it was not. | Lesson 72 |
| Hit rate | How many of 100 questions the cache could answer. | Lesson 72 |
| HMAC | A signature made with one common secret key. Only who has the key can make or check it. | Lesson 66 |
| HNSW | An index for vectors. It goes from neighbour to neighbour. | Lesson 91 |
| Host | A company that gives you a computer on the internet for your app. | Lesson 102 |
| Host header | The name of the server that a visitor wants to reach. A visitor can forge it. | Lesson 51 |
| HSTS | A header that tells the browser: use only HTTPS with us. | Lesson 60 |
| HTTP | The agreed way that web clients and servers write questions and answers. | Lesson 6 |
| HTTPS | HTTP that others on the way cannot read. | Lesson 6 |
| Hybrid search | A search by words and by meaning, with one list as the result. | Lesson 93 |
| I/O | Input and output: waiting for a network, a disk or a database. | Lesson 20 |
| Idempotency key | A name for one wish. With the same key, the wish is fulfilled only once. | Lesson 40 |
| Idempotent | You can repeat it, and nothing more happens. | Lesson 40 |
| Identity map | The Session's list of its objects. One row is always one object. | Lesson 29 |
| idle_in_transaction_session_timeout | How long an open transaction may do nothing, before PostgreSQL ends it. | Lesson 46 |
| Image | The packed box of Docker, as you download it. It never changes. | Lesson 36 |
| Index | A sorted list of values with the places of their rows, like a card catalogue. | Lesson 41 |
| Inference | Using a trained model. | Lesson 84 |
| Injection | Data from outside becomes a command, because both share one text. | Lesson 63 |
| Integrity | The data is still the same as when the right person made it. | Lesson 66 |
| `IntegrityError` | SQLAlchemy's error when a rule of a table says no. | Lesson 31 |
| Invalidation | Throwing away a cached answer, because it is not true any more. | Lesson 72 |
| Inventory | A written list of all routes and versions of an API. | Lesson 69 |
| IP address | The number that identifies a computer on a network. | Lesson 6 |
| ISBN | The number that identifies a book. | Lesson 3 |
| Isolation level | How much a transaction sees of the work of others. | Lesson 38 |
| Jitter | A bit of chance in a waiting time, so that not all come back together. | Lesson 74 |
| Job queue | A list of written jobs that wait for a worker. | Lesson 23 |
| Join | Putting rows of several tables together, for one question. | Lesson 26 |
| JSON | A strict way to write data as text, which every language can read. | Lesson 7 |
| JSON Schema | A description of which JSON is allowed. | Lesson 89 |
| JWT | JSON Web Token. A small signed text with facts. Everybody can read it, but nobody can change it. | Lesson 54 |
| Key | The label you use to find a value in a dictionary. | Lesson 3 |
| Keyset pagination | Asking for the rows after the last one that you have seen. | Lesson 44 |
| Label | A detail of a metric, such as the route. It must have few possible values. | Lesson 77 |
| Latency | How long one visitor waits for the answer. | Lesson 70 |
| Layer (code) | A border between parts of the code with different reasons to change. | Lesson 81 |
| Layer (image) | One step of a Dockerfile. If nothing changed, Docker takes it from last time. | Lesson 78 |
| Lazy loading | Fetching a linked thing only when somebody touches it. | Lesson 33 |
| Leak | Something is taken and never given back, or private facts get out. | Lesson 16 |
| Let's Encrypt | An office that gives out certificates for free, by machine. | Lesson 79 |
| Lifespan | The time from the start of an app to its stop. | Lesson 18 |
| List | Several values in order. | Lesson 3 |
| `Literal` | A type hint that allows only the exact values you list. | Lesson 12 |
| Little's law | Visitors inside = visitors each second × seconds that each one stays. | Lesson 70 |
| LLM | A large language model. It writes text, one token after another. | Lesson 84 |
| Load shedding | To send some visitors away at once with an honest answer, so that the others are served well. | Lesson 100 |
| Load test | Many artificial visitors at once, to see what the app can carry. | Lesson 71 |
| Localhost | This computer. Its address is `127.0.0.1`. | Lesson 6 |
| Lock | Lets only one thread at a time into a piece of code. | Lesson 20 |
| Lock file | A list of the exact package versions a project uses. Ours is `uv.lock`. | Lesson 1 |
| lock_timeout | How long a command waits for a lock, before it gives up. | Lesson 43 |
| Log | A written record of what a program did. | Lesson 9 |
| Log injection | A visitor sends text that looks like a line of our log. | Lesson 50 |
| Log level | How important a log line is: INFO, WARNING, ERROR or CRITICAL. | Lesson 67 |
| Logging filter | A small object that sees each log line before it is written. | Lesson 50 |
| Lost update | Two programs read the same value, and the second save overwrites the first. | Lesson 38 |
| `lru_cache` | A decorator that remembers a function's answer, so it runs only once. | Lesson 12 |
| Lua | A small language. Redis runs scripts in it. | Lesson 82 |
| Machine learning | A program finds its rules in many examples, instead of a person writing them. | Lesson 84 |
| Managed database | A database that the host looks after: updates, backups and repairs. | Lesson 102 |
| Markdown | A simple way to write formatted text with normal signs, such as `**bold**`. | Lesson 98 |
| Mass assignment | An attack: a visitor sends extra fields, and the app saves them. | Lesson 11 |
| max_connections | The most connections that a PostgreSQL server allows, for all programs together. | Lesson 46 |
| MCP | An agreement about how assistants and tools talk to each other. | Lesson 95 |
| Median | The value in the middle: half are quicker, half are slower. Also called p50. | Lesson 70 |
| Megabyte (MB) | About one million bytes. A byte is the space for one simple letter. | Lesson 5 |
| Memory | The fast, limited space where a running program keeps its values. | Lesson 5 |
| Merge | Joining the work of two branches. | Lesson 2 |
| Merge conflict | Two branches changed the same lines, so Git asks you to choose. | Lesson 2 |
| Method (HTTP) | The word that says what to do with a resource, such as `GET` or `POST`. | Lesson 7 |
| Method (of a class) | A function that belongs to an object. | Lesson 4 |
| Metric | A number about the app that is measured all the time. | Lesson 77 |
| MFA | A second proof at the login, such as a code from an app or a passkey. | Lesson 65 |
| Microsecond | One millionth of a second. | Lesson 3 |
| Microservices | Many small programs with their own databases, instead of one. | Lesson 83 |
| Middleware | Code that wraps the whole app. It sees every request and every answer. | Lesson 49 |
| Migration | One numbered step that changes the tables of a database. | Lesson 37 |
| Millisecond (ms) | One thousandth of a second. | Lesson 6 |
| Model | A class that describes what good data looks like. | Lesson 10 |
| Model (AI) | A very large number of learned numbers that turns an input into an answer. | Lesson 84 |
| Model (SQLAlchemy) | A class that describes a table. | Lesson 28 |
| Module | A Python file that has been imported. | Lesson 18 |
| Monolith | One program with everything in it. | Lesson 83 |
| Multipart form data | The format in which a browser sends files. | Lesson 21 |
| Mutable | Can be changed after it is made. A list is mutable. | Lesson 4 |
| Mutation testing | Damaging the code on purpose, to see whether a test notices. | Lesson 24 |
| N+1 problem | One question for a list, and then one more for each of its entries. | Lesson 33 |
| Naming convention | A pattern that gives every rule and index a name that we know. | Lesson 37 |
| Network | A group of connected computers. The internet joins networks all over the world. | Lesson 6 |
| Normalisation | Planning tables so that each fact stands in only one place. | Lesson 26 |
| `NULL` | SQL's word for "no value". | Lesson 25 |
| OAuth2 | An agreement about how a program gets a token in the name of a person. | Lesson 57 |
| Object | One real thing made from a class. The filled-in form. | Lesson 4 |
| Offset | How many rows to skip, before the first one is shown. | Lesson 44 |
| OpenAPI | A standard way to describe an API. FastAPI writes it from your code. | Lesson 8 |
| OpenTelemetry | An agreement about how programs write down traces and metrics. | Lesson 77 |
| Optimistic locking | Look without a lock, and save only if nothing has changed since. | Lesson 39 |
| Origin | The beginning of an address: scheme, host and port. | Lesson 51 |
| ORM | Object-relational mapper. It turns rows into objects, and changes of objects into SQL. | Lesson 28 |
| Orphan | A child that was taken out of its parent's list. | Lesson 32 |
| Outbox | A message is first saved in the own database, and sent later. | Lesson 83 |
| Pagination | Showing a long list in pieces. | Lesson 44 |
| Parameter | The name a function uses for something it is given. | Lesson 3 |
| Parametrized test | One test that runs several times, each time with other values. | Lesson 24 |
| Partial index | An index that holds only the rows that fit a condition. | Lesson 42 |
| Partition | One of the smaller tables that a large table is made of. | Lesson 48 |
| Partitioning | Splitting one large table into many smaller ones, by a rule. | Lesson 48 |
| Passage | A piece of a text, about one paragraph, with an embedding of its own. | Lesson 92 |
| Password spraying | Trying one common password with many accounts. | Lesson 65 |
| Path | The part of a request that says what you want, such as `/books/dune`. | Lesson 6 |
| Path traversal | An attack: a file name such as `../x` leads out of the folder that you chose. | Lesson 21 |
| Percentile (p95, p99) | p95 = 200 ms means: 95 of 100 visits needed at most 200 ms. | Lesson 70 |
| Persistent object | An object that is in a Session, and also has a row in the table. | Lesson 29 |
| Pessimistic locking | Lock the row first, and then look. Others wait. | Lesson 39 |
| pg_stat_statements | An extension that counts each kind of question, and adds up its time. | Lesson 47 |
| pgvector | A part that you add to PostgreSQL. It saves vectors and compares them. | Lesson 90 |
| Pickle | Python's way to save objects. Opening one can run code, so never open one from a stranger. | Lesson 66 |
| Platform (PaaS) | A host that runs your app for you. You do not look after the server. | Lesson 102 |
| Port | A number that says which program on a computer you want. | Lesson 6 |
| PostgreSQL | A database server for many users at once. | Lesson 36 |
| Pre-ping | A small check before a connection from the pool is used. | Lesson 46 |
| Preflight | The question "may I?" that a browser sends before an unusual request. | Lesson 51 |
| Primary key | The column that names each row. It is different for each row, and never changes. | Lesson 25 |
| Process | A running program with its own memory. | Lesson 20 |
| Production | The place where real people use the app. | Lesson 12 |
| Profiler | A tool that shows where a program spends its time. | Lesson 71 |
| Prometheus | A program that collects metrics, and draws and watches them. | Lesson 77 |
| Prompt | Everything that we send to a language model: the rules, the texts and the question. | Lesson 87 |
| Prompt injection | A text gives orders to a model, and the model obeys. | Lesson 97 |
| Protocol | An agreement about how two sides talk. | Lesson 6 |
| Provider | A company that runs a model for us, and sends a bill. | Lesson 87 |
| Pruning | Leaving out the parts that cannot contain an answer. | Lesson 48 |
| Pure ASGI middleware | A class that wraps the app and works with `scope`, `receive` and `send`. It is very cheap. | Lesson 50 |
| Push | Sending your commits to another place, such as GitHub. | Lesson 2 |
| Pydantic | The tool that compares data with a model. | Lesson 10 |
| pytest | The tool we use to run tests. | Lesson 3 |
| Python | A language for giving a computer instructions, and the program that carries them out. | Lesson 1 |
| Query | The part of an address after `?`, used to narrow down a list. | Lesson 9 |
| Race condition | A mistake where the result depends on who comes first. | Lesson 20 |
| RAG | First find the right texts, then let the model write from them. | Lesson 92 |
| Raise | To stop with an exception. | Lesson 3 |
| Rate limiting | A limit for the number of requests that one visitor may send. | Lesson 52 |
| Read replica | A second database that repeats all changes, a little later. It is only for reading. | Lesson 47 |
| Read your own writes | Whoever has changed something must see the change. | Lesson 47 |
| Recall | Which part of the really best answers a search has found. | Lesson 91 |
| Reciprocal rank fusion | A way to join two lists by the places, and not by the scores. | Lesson 93 |
| Redis | A very quick store in the memory, which all copies of an app share. | Lesson 72 |
| ReDoS | An attack with a text for which a search pattern needs extremely long. | Lesson 101 |
| Refactoring | Changing the inside of a program while the outside stays the same. | Lesson 18 |
| Refresh | Reading an object's row again right now. | Lesson 30 |
| Refresh token | A long-lived token that is only used to get a new access token. | Lesson 55 |
| Relationship | How things in two tables belong together: one to many, or many to many. | Lesson 26 |
| Replay | An old, real message is sent a second time. | Lesson 66 |
| Repository (code) | The only part of the code that asks the database for a kind of thing. | Lesson 81 |
| Repository (repo) | A project folder whose history is kept by Git. | Lesson 2 |
| Request | A question sent by a client. | Lesson 6 |
| Request ID | A number for one request, in every log line and in the answer. | Lesson 50 |
| Reranking | Looking at the few best results again, more slowly and more exactly. | Lesson 93 |
| Resource | A thing that an address names, such as one book. | Lesson 7 |
| Response | The answer sent by a server. | Lesson 6 |
| `response_model` | Tells FastAPI which fields may go out in an answer. | Lesson 11 |
| REST | A set of ideas for clear web addresses. The address names a thing, and the method says what to do. | Lesson 7 |
| Restore | To turn a backup into a working database again. | Lesson 103 |
| Retry | Trying the same request again after a failure. | Lesson 74 |
| Reverse proxy | A program in front of the app that receives all visitors. | Lesson 79 |
| Revocation | Taking back a token before it runs out. | Lesson 55 |
| Risk | How likely something bad is, times how bad it would be. | Lesson 101 |
| Role | What a person is, such as member or librarian. It limits what they may do. | Lesson 57 |
| Rollback | Taking back all changes since the last commit. | Lesson 25 |
| Rolling release | Replace the copies of the app one by one, so that some always work. | Lesson 80 |
| Rotation (tokens) | Each refresh token works once, and is exchanged for a new one. | Lesson 55 |
| Router (`APIRouter`) | A group of routes that an app can include. | Lesson 18 |
| Row | One thing in a table, such as one book. | Lesson 25 |
| RPO | How much data may be lost, counted in time. With one backup each night, up to a day. | Lesson 103 |
| RTO | How long it may take until all works again after an accident. | Lesson 103 |
| Runbook | A guide for an emergency. It says what to do, step by step. | Lesson 103 |
| Salt | Random letters that are hashed together with a password, so that equal passwords look different. | Lesson 53 |
| SameSite | A rule in a cookie: when does the browser keep it back? | Lesson 56 |
| Sampling | Looking only at a part, such as one of 100 traces. | Lesson 77 |
| SBOM | A list of all parts of a program, in a form that other programs can read. | Lesson 61 |
| Scaling out | More machines or more copies. The app must be stateless. | Lesson 82 |
| Scaling up | One bigger machine. | Lesson 82 |
| Scope | A word in a token that says what one may do with this token. | Lesson 57 |
| `scope` (of a dependency) | How long a dependency is kept: for the function, for the whole request, or for the lifespan of the app. | Lesson 16 |
| `SecretStr` | A Pydantic type that hides its value when it is printed. | Lesson 11 |
| Security review | A search for weaknesses in a whole app, with a plan and a list at the end. | Lesson 101 |
| Semaphore | A counter of free places. Who finds none waits until somebody gives one back. | Lesson 100 |
| Sequential scan | Reading a whole table from the beginning to the end. | Lesson 41 |
| Server | The side that waits for questions and answers them. | Lesson 6 |
| Server-sent events (SSE) | News from the server over one open HTTP answer. Only the server speaks. | Lesson 22 |
| Service (code) | A function or class that knows the rules, but nothing about HTTP. | Lesson 81 |
| Session | The ORM's desk. It holds a transaction, and the objects that you work with. | Lesson 28 |
| Session (login) | A long random number for a visitor. Our list knows who it is. | Lesson 54 |
| `sessionmaker` | A factory that makes a fresh Session for each job. | Lesson 28 |
| Set (`set`) | A group of values with no order and no repeats. | Lesson 11 |
| Setting | A value that may differ between computers, kept outside the code. | Lesson 12 |
| Signature | A value that proves that a text comes from somebody with the secret key, and was not changed. | Lesson 54 |
| SIGTERM and SIGKILL | The signals "please stop" and "stop at once". | Lesson 75 |
| `SKIP LOCKED` | Leave out rows that somebody else has locked, and do not wait. | Lesson 83 |
| Slow query log | A list of the questions that needed more than a certain time. | Lesson 47 |
| Soft delete | Marking a row as removed, and not deleting it. | Lesson 32 |
| Span | One step in a trace, with its beginning and its end. | Lesson 77 |
| SQL | The language for speaking to a relational database. You say what you want, not how to get it. | Lesson 25 |
| SQL injection | An attack in which a visitor's words become part of an SQL command. | Lesson 25 |
| SQLAlchemy | The best-known database package for Python. | Lesson 27 |
| SQLite | A small database that keeps everything in one file. | Lesson 25 |
| SSH | The encrypted way to type commands on another computer. | Lesson 102 |
| SSRF | An attacker makes your server send requests to places that they cannot reach themselves. | Lesson 59 |
| Staging area | The changes you have chosen for the next commit. | Lesson 2 |
| Stale object | An object whose values are older than those in the table. | Lesson 34 |
| Starlette | The toolkit under FastAPI. It finds the function for each path. | Lesson 14 |
| State | What an app knows from earlier visits. | Lesson 82 |
| Stateless | Does not remember earlier requests. | Lesson 6 |
| statement_timeout | How long one command may run, before PostgreSQL stops it. | Lesson 46 |
| Statistics | What the database knows about the values in a table. It uses this to choose a way. | Lesson 41 |
| Status code | A number in a response that says how it went. | Lesson 6 |
| Streaming | Sending an answer piece by piece, before all of it is ready. | Lesson 22 |
| Structured log | Log lines with named fields, such as JSON, so that programs can search them. | Lesson 76 |
| Structured output | An answer of a model that has an agreed shape. | Lesson 89 |
| Supply chain | Everything that comes into your project from others, such as packages and tools. | Lesson 61 |
| Table | Rows and columns that hold facts about one kind of thing. | Lesson 25 |
| Table lock | A lock on a whole table. Some commands take a strong one, and stop everybody. | Lesson 43 |
| Task | A job that has been handed to the event loop. | Lesson 13 |
| Test | A function that checks another function. | Lesson 3 |
| TestClient | A tool that sends requests to your app inside a test, without a server. | Lesson 8 |
| Thread | One line of work inside a program. | Lesson 20 |
| Thread pool | A small group of threads that are used again and again. | Lesson 20 |
| Threat model | A written list: what can go wrong, who would misuse it, and what we do about it. | Lesson 64 |
| Throughput | How many visits are answered in each second. | Lesson 70 |
| Time limit (timeout) | The longest time that we are willing to wait. | Lesson 13 |
| Timeout | The longest time you are willing to wait. | Lesson 6 |
| TLS handshake | The first messages of an HTTPS connection: show the certificate, agree on a key. | Lesson 79 |
| Token | A text that stands for a login or a permission. | Lesson 54 |
| Token (AI) | A piece of a text, often a part of a word. Models count and cost in tokens. | Lesson 84 |
| Token bucket | A way to limit requests: each one costs a token, and new tokens arrive all the time. | Lesson 52 |
| Tool calling | A model asks our app to do something, and our code decides. | Lesson 94 |
| Trace | The way of one request through all parts, step by step. | Lesson 77 |
| Traceback | The trail of steps that led to a crash. Read it from the bottom up. | Lesson 1 |
| Training | Showing a model many examples until its numbers fit. | Lesson 84 |
| Transaction | Changes that happen all together, or not at all. | Lesson 27 |
| Trigram | A group of three letters. With them, an index can find the middle of a word. | Lesson 100 |
| TTL | How long an entry in the cache may live. | Lesson 72 |
| Type checker | A program that reads the type hints and finds mistakes without running the code. Ours is mypy. | Lesson 80 |
| Type hint | A note saying what kind of value is expected. Python does not enforce it. | Lesson 3 |
| Unbounded consumption | Nobody has limited how much a model may be used, and what it may cost. | Lesson 96 |
| Unit of work | The Session collects changes, and writes them together in the right order. | Lesson 29 |
| Untracked | A file that Git can see but has never saved. | Lesson 2 |
| `UploadFile` | FastAPI's type for a file that a visitor sends. | Lesson 21 |
| Uvicorn | The server program that listens on a port and passes requests to FastAPI. | Lesson 8 |
| Validation | Checking that data follows the rules before using it. | Lesson 10 |
| Variable | A name for a value. | Lesson 3 |
| Vector | A list of numbers, seen as an arrow. | Lesson 90 |
| Version | A number that names one edition of a package. | Lesson 1 |
| Virtual environment | A private set of packages for one project. Ours is in the `.venv` folder. | Lesson 1 |
| Volume | A store outside the container. What is in it survives. | Lesson 36 |
| VPS | A rented part of a big computer. It behaves like a computer of your own. | Lesson 102 |
| WebSocket | An open connection on which both sides can speak at any time. | Lesson 22 |
| Worker | A program that takes jobs from a queue and does them. | Lesson 23 |
| Worker (Uvicorn) | One of several processes that run the same app on one machine. | Lesson 78 |
| Wrapper | A new function placed around an old one. | Lesson 4 |
| Write skew | Two transactions decide with the same facts, change different rows, and break a rule together. | Lesson 38 |
| `X-Forwarded-For` | A header in which a proxy says who the visitor is. | Lesson 79 |
| yield_per | Fetch a long result in batches, and forget the old rows. | Lesson 45 |
