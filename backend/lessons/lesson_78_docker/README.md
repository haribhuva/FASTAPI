# Lesson 78: Docker images and workers

After this lesson your app is packed into a box that runs on every computer, and you can choose with a reason how many workers it gets.

> **What was checked, and what was not.** The computer on which this lesson was written has no Docker. So no `docker` command was run there. Instead, we carried out **each step of the recipe by hand** in an empty folder: install the packages, copy the files, make the tables, start, ask for the health, stop. All of that worked. All numbers in section 6 are real. Please check the `docker` commands on your own device.

## 1. The problem

"On my computer it works." On the other one, there is another Python. One package is missing. Somebody forgot the migration. And a setting is wrong.

In lesson 36, you **used** a box that others had packed: PostgreSQL. Today you pack your own.

And then the second question: the app is slow, and the computer has six cores. Five of them are doing nothing. Why?

## 2. First principles

You know the words from lesson 36: an **image** is the packed box, and a **container** is a running one.

A **Dockerfile** is the recipe for an image. Docker works through it line by line. After each line, it keeps the result, as a **layer**. If you build again, Docker looks at each line: has anything changed? If not, it takes the finished layer. **From the first change on, everything below is done again.** So the order of the lines decides whether you wait two seconds or two minutes.

**In the library:** you pack a moving box. The heavy books that never change go to the bottom. The papers that you need every day lie on top. Otherwise you unpack everything for one letter.

**Where this picture stops being accurate:** you can take a paper out of a box. A layer stays **for ever**. If you copy a secret in one line, and delete it in the next one, it is still in the image.

**Workers.** A Python process has a lock, so that only one thread calculates at a time (lesson 20). So one process uses about one core. For more, you need more **processes**. Uvicorn calls them **workers**.

## 3. Make it work

The recipe of our app is [Dockerfile](../../Dockerfile). It has two parts. In the first box, we only install:

```dockerfile
FROM python:3.14.4-slim-trixie AS packages
COPY --from=ghcr.io/astral-sh/uv:0.13.9 /uv /bin/uv
WORKDIR /library
...
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev
```

- `FROM`: the image on which we build. This one has Python in it.
- `COPY --from=`: take a file out of another image. So we get `uv` without installing it.
- `WORKDIR`: the folder for all lines that follow.
- `COPY pyproject.toml uv.lock`: only these two files, and not our code.
- `RUN`: carry out a command. `--no-dev` leaves out pytest and other tools that only you need.

The second box begins again, with an empty Python, and takes only what is finished:

```dockerfile
FROM python:3.14.4-slim-trixie
RUN useradd --uid 10001 --no-create-home --shell /usr/sbin/nologin library
...
COPY --from=packages /library/.venv ./.venv
COPY app ./app
...
USER 10001
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", ...]
```

- Only this second box is delivered. The tool `uv` stays behind.
- `useradd`: make a user without a home folder and without a login.
- `ENV`: settings inside of the box. `PATH` lets it find `uvicorn`. The others tell `uv` and Python how to work with files, and to show log lines at once.
- `EXPOSE`: only a note about the port. It opens nothing.
- `USER 10001`: from here on, no administrator any more.
- `CMD`: what happens when the box starts.
- `--host 0.0.0.0`: listen to calls from outside of the box. `127.0.0.1` would be only the box itself.

[step1_works.py](step1_works.py) reads this recipe, and says which lines run again after a change:

```bash
uv run python -m lessons.lesson_78_docker.step1_works
```

```text
after a change in app/books.py
   COPY app ./app
   ENV PATH="/library/.venv/bin:$PATH" PYTHONUNBUFFERED=1 PYTHO
   USER 10001
   EXPOSE 8000
   CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port
after a change in uv.lock
   COPY pyproject.toml uv.lock ./
   RUN uv sync --locked --no-dev
```

A change in the code installs nothing. (After a change in `uv.lock`, the second box also takes the new packages. Our small program does not show that.)

### Build and start it

```bash
docker compose --profile app up --build --detach --wait
```

[compose.yaml](../../compose.yaml) has three new boxes with `profiles: [app]`. A normal `docker compose up` leaves them out, because you do not need them while you develop.

1. `migrate` runs `alembic upgrade head`, and ends.
2. `app` starts only after that: `condition: service_completed_successfully`.
3. `worker` comes in lesson 83. Ignore it for now.

Some signs in this file are new:

- `&app-settings` gives a block a name, and `*app-settings` puts it in again. So we write the settings only once. **Only the settings in this block reach the box.** If you need another one from your `.env`, such as `LIBRARY_DATABASE_POOL_SIZE`, add a line for it here.
- `restart: unless-stopped`: if the program ends, Docker starts it again.
- `start_period: 20s`: the app has 20 seconds to start, before a failed check counts.

Then open http://127.0.0.1:8000/docs. In Docker, the boxes have names. So the address of the database is `@database:5432` there, and no longer `@127.0.0.1:5433`.

## 4. Make it break

[careless.Dockerfile](careless.Dockerfile) works too. You find such recipes everywhere:

```dockerfile
FROM python:latest
WORKDIR /library
COPY . .
ENV LIBRARY_DATABASE_PASSWORD=not-a-real-password
RUN pip install uv && uv sync
EXPOSE 8000
CMD uv run uvicorn app.main:app --host 0.0.0.0 --reload
```

```bash
uv run python -m lessons.lesson_78_docker.step2_breaks
```

```text
after a change in app/books.py
   COPY . .
   ENV LIBRARY_DATABASE_PASSWORD=not-a-real-password
   RUN pip install uv && uv sync
   EXPOSE 8000
   CMD uv run uvicorn app.main:app --host 0.0.0.0 --reload
```

You correct one letter, and all packages are installed again. And that is not the worst.

## 5. Make it right

[step3_better.py](step3_better.py) is a small inspector:

```bash
uv run python -m lessons.lesson_78_docker.step3_better
```

```text
careless.Dockerfile
   no exact version: python:latest
   a secret stays in the image for ever
   the app runs as administrator
   CMD is a text, so a shell stands before the app
   --reload is only for your own computer
   each change of the code installs all packages again
Dockerfile
   nothing found
```

1. **An exact version.** `latest` is another Python tomorrow.
2. **No secrets.** Everybody who has the image can read them. They come from outside, when the box **starts**.
3. **No administrator.** If somebody breaks into the app, they should be able to do as little as possible.
4. **`CMD` as a list.** With a text, Docker starts a shell first, and the shell starts the app. Then the signal to stop goes to the shell, and may never reach Uvicorn (lesson 75).
5. **No `--reload`.** It watches all files, and costs power.
6. **First the packages, then the code.**

### What must not get into the box

`COPY . .` takes everything, also `.env` with your real password. The file [.dockerignore](../../.dockerignore) prevents it. Ours forbids **everything**, and then allows single things:

```text
*
!pyproject.toml
!uv.lock
!alembic.ini
!migrations
!app
```

It is an allow list, as in lesson 11. A new secret file stays outside, even if nobody thinks of it.

### A box with closed doors

In `compose.yaml`, the app may do very little:

```yaml
read_only: true
tmpfs: [/tmp]
cap_drop: [ALL]
security_opt: ["no-new-privileges:true"]
```

It cannot write any file, except into `/tmp`, and that is only memory. It has no special rights, and cannot get new ones.

The polite stop has 8 seconds (`--timeout-graceful-shutdown 8`), because Docker waits for 10.

## 6. Make it fast

How many workers? [measure.py](measure.py) asks two pages with 16 visitors. One calculates for some time. The other one only waits, as if for a database.

```bash
uv run python -m lessons.lesson_78_docker.measure
```

Our computer: 6 cores, 14 GB of memory, Python 3.14.4.

| Workers | Calculating: each second | Waiting: each second | Memory |
|---|---|---|---|
| 1 | 28 | 270 | 42 MB |
| 2 | 51 | 292 | 107 MB |
| 4 | 92 | 293 | 184 MB |
| 8 | **127** | 292 | 339 MB |

- **Calculating:** two workers are nearly twice as fast. With eight, it is only 4.5 times. There are only six cores, and the test program needs power too.
- **Waiting:** more workers bring **nothing**. Threads can wait together in one process. 16 visitors ÷ 0.05 s = 320 is the limit (Little's law), whatever you do.
- **Memory** grows with each worker. (This is a tiny app. The Smart Library needs more for each one.)

Our library waits for its database most of the time. So: begin with **one or two**, measure, and then decide.

**And do the sum from lesson 46 again:** each worker has a pool of its own. 8 workers × 5 connections = 40.

### Workers in one box, or several boxes?

You can write `--workers 4`. Or you start the box four times, with one worker each. We take the second way:

- If the program in one box ends, Docker starts it again, and the others go on. (If it only hangs, Docker marks the box as `unhealthy`, but does not restart it. Larger systems, such as Kubernetes, do.)
- Each box has its own page with numbers (lesson 77). With several workers in one box, only the first one could open the port 9100, and the others would not start. Then you would have to set `LIBRARY_METRICS_PORT` to 0.
- You can add boxes on a second computer.

On a single server without such a guard, `--workers` is simpler.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| Docker | One more tool to learn and to keep up to date | For a small app on one server, a normal start can be enough |
| `slim` image | Some tools are missing, for example `curl` | If a package must be compiled |
| Exact versions | You must renew them yourself, also for security (lesson 61) | Never. But put a date for it into your calendar |
| Many workers | Memory, and connections to the database | If the app mostly waits |

## What changed in the Smart Library

- [Dockerfile](../../Dockerfile), [.dockerignore](../../.dockerignore), and the boxes `migrate` and `app` in [compose.yaml](../../compose.yaml).
- In the box, the app writes JSON lines (lesson 76), and has its page with numbers at door 9100. This door is not published. So only other boxes reach it.
- The box asks `/health/ready` every 10 seconds.

## Remember

- What rarely changes goes to the top of the recipe.
- A layer never forgets. No secrets in an image.
- Not as administrator, with exact versions, and `CMD` as a list.
- More workers help with calculating, not with waiting.
- Each worker has its own pool, its own memory, and its own counters.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [Docker: Building best practices](https://docs.docker.com/build/building/best-practices/)
- [Docker: Dockerfile reference](https://docs.docker.com/reference/dockerfile/), about the two forms of `CMD`
- [uv: Using uv in Docker](https://docs.astral.sh/uv/guides/integration/docker/)
- `reference/fastapi/docs/en/docs/deployment/docker.md`, about one process in each container
- We checked that the images `python:3.14.4-slim-trixie`, `redis:8.12.2` and `ghcr.io/astral-sh/uv:0.13.9` exist.
- [test_lesson.py](test_lesson.py) checks the recipe. It needs no Docker.
