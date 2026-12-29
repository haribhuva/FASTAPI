# Lesson 36: Moving to PostgreSQL in Docker

After this lesson, a real database server runs on your computer, and the Smart Library keeps its books there.

> **What was checked, and what was not.** All programs and numbers in this lesson come from real runs with PostgreSQL 16.16, installed directly on a computer. The `docker` commands follow the official documentation. In December 2026, we also ran the real `docker` commands on one computer: the database starts, and the app works with it.

## 1. The problem

SQLite was a good start: one file, and nothing to install. But two things will hurt us now.

First, it is too friendly. It saves the word "many" as a number of copies, and says nothing.

Second, only one person can write at a time. While one librarian is changing a book, all others wait, even if they want a different book.

The next lessons are about many users and large tables. For these, we need the kind of database that real companies use.

## 2. First principles

SQLite is a **library** inside your program. Your program opens the file itself.

PostgreSQL is a **server**. It is a program of its own that runs all the time. Only this program touches the files. Everybody else sends it questions, over a connection. So it can put order into the work of many visitors: it knows who is changing which row.

```mermaid
flowchart LR
    subgraph one["SQLite"]
        A1["your app"] --> F1[("file")]
    end
    subgraph two["PostgreSQL"]
        A2["app 1"] --> P["server"]
        A3["app 2"] --> P
        P --> F2[("files")]
    end
```

**What is Docker?** To install a server by hand, you must copy many files to the right places. Two projects may want different versions. **Docker** solves this. It runs a program in a closed box, with everything that the program needs.

- An **image** is the packed box, as you download it. It never changes.
- A **container** is a running box, made from an image. You can throw it away and make a new one.
- A **volume** is a store outside the box. What must survive goes there.
- A **port** is a numbered door of a computer. We make a hole in the box: door 5433 of your computer leads to door 5432 inside.

**In the library:** with SQLite, every visitor walks to the shelves alone, and the room has one key. With PostgreSQL, there is an archivist. Everybody asks at the counter, and the archivist serves many at once.

**Where this picture stops being accurate:** the archivist is not one person. PostgreSQL starts a separate process for every connection.

## 3. Make it work

### Install Docker

On Ubuntu, these commands install it. They need your password:

```bash
sudo apt install docker.io docker-compose-v2
sudo usermod -aG docker $USER
```

`sudo` runs one command as the administrator. The second line lets you use Docker without it. **Know what that means:** a member of the group `docker` can do everything on this computer, like an administrator. Log out and in again afterwards. For other systems, see [docs.docker.com](https://docs.docker.com/get-started/get-docker/).

### Describe the box

**Compose** is the part of Docker that reads a file with a description, and starts the boxes in it.

From [compose.yaml](../../compose.yaml):

```yaml
services:
  database:
    image: postgres:16.16
    environment:
      POSTGRES_USER: library
      POSTGRES_PASSWORD: ${LIBRARY_DATABASE_PASSWORD:?Copy .env.example to .env first}
      POSTGRES_DB: library
    ports:
      - "127.0.0.1:5433:5432"
    volumes:
      - library-data:/var/lib/postgresql/data
```

- `image: postgres:16.16`: the exact version. With only `postgres`, you could get another version tomorrow.
- `${LIBRARY_DATABASE_PASSWORD:?...}`: Compose reads the password from your `.env` file. If it is missing, Compose stops.
- `127.0.0.1:` before the ports: only your own computer may connect. Without it, others in the same network could knock at this door.
- `library-data`: the volume. The books survive when the box is thrown away.

The file also has a `healthcheck`. It asks every two seconds: "are you ready?"

### Start it

If you have no `.env` file yet, copy the example. If you have one, add the two new lines from [.env.example](../../.env.example) to it.

```bash
cp .env.example .env
```

Open `.env` and choose your own password. Use only letters, digits and `-`. (Docker gives `$` a special meaning, and then the app and the database would know two different passwords.) Then:

```bash
docker compose up --detach --wait
docker compose ps
```

`--detach` runs the box in the background. `--wait` comes back only when the database is ready.

> **A trap:** the password in `.env` counts only when the database is made for the **first** time. If you change it later, the old one stays valid. While there is nothing important in it, you can start again: `docker compose down --volumes`. **This deletes all books.**

### Talk to it

The address has a new form:

```text
postgresql+psycopg://library@127.0.0.1:5433/library
   kind   + driver     user    computer  door database
```

`psycopg` is the driver, a new package. `uv sync` installs it.

From [step1_works.py](step1_works.py):

```python
with practice_database() as engine:
    fill(engine)
    ...
    with Session(engine) as session:
        titles = session.scalars(select(Book.title).order_by(Book.id))
```

`practice_database` is a new helper in [app/practice_database.py](../../app/practice_database.py). One server can hold many databases. The helper makes an empty one, with a name such as `library_practice_4711`, and deletes it at the end. **So no lesson ever touches your real books.**

```bash
uv run python -m lessons.lesson_36_postgres.step1_works
```

```text
driver: postgresql + psycopg
version: 16.16
titles: ['Emma', 'Dune']
```

The Session, the models and `select` are exactly the same as before. Only the address is new.

### If it does not work

| The message says | What it means |
|---|---|
| `Connection refused` | Nobody listens at this door. Is the box running? `docker compose ps` |
| `password authentication failed` | The password in `.env` is not the one from the first start |
| `LIBRARY_DATABASE_URL is not PostgreSQL` | The line is missing in `.env` |
| `No module named 'lessons'` | You are not in the folder `backend` |

`docker compose logs database` shows what the server itself says.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) still uses **SQLite**. First, two librarians work at once. Asha has changed Emma, but has not committed yet. Ravi wants to change **another** book. Then we send three strange commands.

```bash
uv run python -m lessons.lesson_36_postgres.step2_breaks
```

```text
Ravi: database is locked
a word as a number        accepted
a title that is too long  accepted
search for 'dune'         answer: ['Dune']
```

- Ravi waited one second, and then got an error. SQLite locks the **whole file** for writing.
- The table now has a book with "many" copies.
- Our `String(20)` meant nothing. The long title went in.

## 5. Make it right

[step3_better.py](step3_better.py) sends exactly the same to PostgreSQL:

```bash
uv run python -m lessons.lesson_36_postgres.step3_better
```

```text
Ravi: saved
a word as a number        refused: invalid input syntax for type integer: "many"
a title that is too long  refused: value too long for type character varying(20)
search for 'dune'         answer: []
```

PostgreSQL locks only the **row** that Asha is changing. And it takes the types seriously.

Look at the last line too. In PostgreSQL, `LIKE` sees a difference between "dune" and "Dune". In SQLite, it does not, for the letters a to z. Our app uses `icontains`. It ignores the difference in both, but in SQLite only for the letters a to z.

**So test with the same database that you use for real.** A test with SQLite would have told us that everything is fine.

## 6. Make it fast

```bash
uv run python -m lessons.lesson_36_postgres.measure
```

800 small saves, each with its own commit. Our computer: 6 cores, 14 GB of memory, Python 3.14.4, PostgreSQL 16.16 without Docker.

| Database | One librarian | Eight at once |
|---|---|---|
| SQLite | 50 each second | 68 each second |
| PostgreSQL | 145 each second | 317 each second |

Eight librarians help SQLite very little, since they queue for one key. With PostgreSQL, they more than double the work.

These numbers depend mostly on your disk. A commit waits until the disk says "it is written". In Docker, they will be different. The second run gave 43 and 43, and then 120 and 273.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| PostgreSQL | A server that must run, be updated and be backed up | For an app on one device with one user, SQLite is excellent |
| Docker | One more tool to understand | If your company gives you a database server |
| Tests with PostgreSQL | Slower. On our computer, the tests of the app took about 26 seconds, and 5 with SQLite | For quick checks while you type |

## What changed in the Smart Library

- **[settings.py](../../app/settings.py):** a new secret, `database_password`. It is a `SecretStr`, and the address in `.env` has no password. So a printed address cannot give it away. `database_address()` joins both parts.
- **[database.py](../../app/database.py):** only the address changed. The app works with both databases.
- **[conftest.py](../../app/conftest.py):** the tests use SQLite, because that is quick. Before you commit, run them with PostgreSQL too:

```bash
uv run pytest app
TEST_ON=postgres uv run pytest app
```

The books in your old file `library.db` stay there. They do not move by themselves. In the new database, first make the tables, and then add the three examples:

```bash
uv run alembic upgrade head
uv run python -m app.add_examples
```

The next lesson explains the first command.

## Remember

- SQLite is a file with one key. PostgreSQL is a server that locks single rows.
- An image is the packed box, a container is the running one, and a volume survives.
- Pin the version, open the door only to your own computer, and keep the password in `.env`.
- `docker compose down` keeps the books. With `--volumes`, they are gone.
- Test with the database that you really use.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [The PostgreSQL image](https://hub.docker.com/_/postgres), about the variables, and where the volume belongs in version 17 and below. From version 18 on, it is another folder.
- Docker's pages on [`compose up`](https://docs.docker.com/reference/cli/docker/compose/up/), [`compose down`](https://docs.docker.com/reference/cli/docker/compose/down/) and [variables in Compose files](https://docs.docker.com/compose/how-tos/environment-variables/variable-interpolation/)
- [PostgreSQL's versions](https://www.postgresql.org/support/versioning/): version 16 gets updates until November 2028
- `reference/sqlalchemy/doc/build/dialects/postgresql.rst`, about the address and the driver
- [test_lesson.py](test_lesson.py) checks the claims. Without PostgreSQL, its tests are **skipped**, and pytest says so. Skipped does not mean passed.
