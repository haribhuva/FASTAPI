# Lesson 80: CI/CD and releases without a break

After this lesson a machine checks each of your changes, and you can put a new version in place while visitors are inside.

> **What was checked, and what was not.** The releases in this lesson run with real processes, and the numbers are real. We ran the script `deploy/release.sh` with a **pretend** `docker` that only writes down what it is told. We ran the same checks as the file for GitHub on our computer. In December 2026, we also ran the real `docker` commands on one computer: during a release, 242 visits came one after another, and none failed. The file for GitHub has **not** run there yet.

## 1. The problem

It is Friday, 5 pm. You want to put a small correction in place.

You forget to run the tests. You stop the old version, and start the new one. That takes some seconds, and in this time everybody sees an error. Then you notice: the new version does not start at all. Now the library is closed, and you look for the old version with shaking hands.

The next time, you wait three months before you dare to release anything. Then there are 200 changes at once, and it goes wrong again.

## 2. First principles

Two ideas help.

**First: let a machine do what must not be forgotten.** After each change, it runs the same checks in the same order. If one fails, it stops. This is called **CI** (continuous integration). If the machine also puts the new version in place, it is called **CD** (continuous delivery or deployment).

**Second: never be without a working version.** Start the new one **beside** the old one. Look at it. Only if it is well, lead the visitors there. Then say goodbye to the old one. If all copies change at once, this is called a **blue-green release**: blue is the old version, green the new one. If you replace the copies one by one, it is a **rolling release**.

```mermaid
flowchart LR
    A[start the new one] --> B{ready?}
    B -->|yes| C[lead visitors there] --> D[stop the old one politely]
    B -->|no| E[take the new one away]
    E --> F[the old one goes on, nobody noticed]
```

**In the library:** you do not close the old counter to build a new one in its place. You build it next to the old one, try it, and then move the sign.

**Where this picture stops being accurate:** for a while, the old and the new version work **at the same time**, with **the same** database. For the counter, this does not matter. For your tables, it does.

## 3. Make it work

A chain of checks is a simple thing. [step1_works.py](step1_works.py) runs one after another, and stops at the first failure:

```bash
uv run python -m lessons.lesson_80_release.step1_works
```

```text
style: style is fine
tests: failed. We stop here
```

There is a third step, the release. It never came to that. This is the whole secret of CI.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) does what everybody does at first: stop the old version, start the new one. Four visitors come all the time.

```bash
uv run python -m lessons.lesson_80_release.step2_breaks
```

```text
answers: {'1': 60, 'nobody there': 547, '2': 60}
```

60 answers from version 1, 60 from version 2, and between them 547 times nothing. Our tiny app starts in about a second. A real one needs longer.

(Your numbers will be different. Impatient visitors who get an error at once also come back at once, so there are many of them.)

## 5. Make it right

### Side by side

From [step3_better.py](step3_better.py):

```python
new = Copy(version, port)
if not new.is_ready(patience):
    new.stop()
    return False
old = door.copies
door.copies = [new]  # from now on, new visitors go to the new version
for copy in old:
    copy.stop()  # politely: whoever is inside is still served (lesson 75)
return True
```

Look how the earlier lessons come together here: "ready" from lesson 76, the polite stop from lesson 75, and the proxy that tries another copy from lesson 79.

```bash
uv run python -m lessons.lesson_80_release.step3_better
```

```text
version 2:      (True, {'1': 228, '2': 76})
broken version: (False, {'1': 360})
```

Nobody saw an error. And the second line is the best one: the broken version **never met a visitor**.

### The tables are the difficult part

For some seconds, the old and the new version ask the same tables. So **the old version must be able to live with the new tables**. In lesson 43 you learned how: first add, then use, and take away only in a **later** release.

For example, you want to rename a column. In one step, it is impossible without a break. In three releases, it works: add the new one, use it, delete the old one.

And one more advantage: if the new version is bad, you can go **back** to the old one, because the tables still suit it. Take the older code with Git, and leave the migration out. The old code does not know the newest migration, and Alembic would stop with an error:

```bash
git switch --detach the-older-commit
BACK=1 bash deploy/release.sh
```

### For our library

[deploy/release.sh](../../deploy/release.sh) does it with Docker, on your server:

1. Build the new version.
2. Run the migrations.
3. Start as many new copies as there were before, beside the old ones. Wait until they are ready, but at most two minutes. If they are not, take them away.
4. Start the new worker. (It comes in lesson 83. It does jobs in the background.)
5. Stop the old copies, one after another.

With `COPIES=3 bash deploy/release.sh` you choose the number of copies yourself.

**For the first start, use the command from lesson 79.** The script only replaces a running app. It does not start the proxy, and it does not notice a changed `Caddyfile`.

**One weak point, honestly:** Docker shows the new copies to the proxy as soon as they run, and not only when they are ready. As long as nobody listens there, the proxy tries another copy. But a version that starts and then gives wrong answers would meet some visitors until step 3 takes it away. Larger systems, such as Kubernetes, wait for "ready" first.

### The machine that checks

[deploy/github-checks.yml](../../deploy/github-checks.yml) is a recipe for **GitHub Actions**. GitHub starts a fresh computer for each push. There it starts PostgreSQL and Redis, installs the packages, and runs:

```text
uv sync --locked
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run alembic upgrade head
uv run alembic check
uv run pytest app
```

If all of this passes, a second job builds the image. So you see whether the `Dockerfile` still works.

`alembic check` asks: is there a change in the models without a migration?

`mypy` is a **type checker**. It reads the type hints of `app/`, and finds mistakes without running the code: a value that may be `None`, or a wrong name in a dictionary. It cannot see whether the answer is right. That is the work of the tests.

This course works only inside of `backend`. But GitHub looks for such files only in `.github/workflows`, at the top of the whole repository. **So you must copy it there yourself.** In the top folder:

```bash
mkdir -p .github/workflows
cp backend/deploy/github-checks.yml .github/workflows/checks.yml
```

Two lines in it are about security (lesson 61):

- `permissions: contents: read`: the machine may read our code, and change nothing.
- `uses: actions/checkout@3d3c42e5...`: a tool of somebody else, in **one exact** version. A name such as `v7` could lead to something else tomorrow.

**We did not automate the release itself.** For that, GitHub would need a key to your server. Begin with the checks. Release with one command, by hand, but often.

## 6. Make it fast

```bash
uv run python -m lessons.lesson_80_release.measure
```

| | Visits | Errors, three runs |
|---|---|---|
| Stop, then start | about 670 | 556, 549, 542 |
| Side by side | about 300 | **0, 0, 0** |

A second question about speed: **how long do the checks take?** If they need half an hour, people stop waiting for them. So put the quick checks first (style: seconds), and the slow ones last.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| Side by side | For a moment, twice the memory and twice the connections (lesson 46) | If a short break at night disturbs nobody. That is honest and simple |
| Changes of tables in several steps | More releases for one change | With a break, one step is enough |
| Release by machine after each push | You need tests that you really trust | As long as you do not trust them |
| Seldom and large releases | It feels safe, and is not. More changes, more suspects | Better small and often |

## What changed in the Smart Library

- [deploy/release.sh](../../deploy/release.sh) and [deploy/github-checks.yml](../../deploy/github-checks.yml) are new.
- The app itself did not change. It has been ready for this since lessons 75 and 76.

## Remember

- Never be without a working version.
- A machine does not forget the tests, also not on Friday.
- First ready, then visitors.
- The old version must be able to live with the new tables.
- Small and often is safer than large and seldom.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [GitHub: Workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)
- [GitHub: Secure use of actions](https://docs.github.com/en/actions/reference/security/secure-use), about exact versions
- [Docker: docker compose up](https://docs.docker.com/reference/cli/docker/compose/up/), about `--wait`, `--scale` and `--no-recreate`
- [Alembic: check](https://alembic.sqlalchemy.org/en/latest/autogenerate.html)
- [test_lesson.py](test_lesson.py) runs the releases, and our script with the pretend `docker`.
