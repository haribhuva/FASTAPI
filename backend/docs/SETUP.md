# Setup guide

This guide gets your computer ready for the course. On this computer the setup is
already done, so you only need **Open the project** and
**Check that it works**. Keep the rest for a new
computer, or for when something breaks.

New words are explained in the [glossary](../GLOSSARY.md).

## Open the project

1. Open the `backend` folder in VS Code.
2. Open the terminal from the menu: **Terminal → New Terminal**.
3. Type `pwd` and press Enter. It shows the folder you are in. The answer should end
   with `/backend`. If it does not, choose **File → Open Folder**, pick `backend`, and open
   a new terminal.

Every command in this course is typed from this folder.

## Check that it works

Type these one at a time:

```bash
uv run python --version
uv run python -c "import fastapi, sqlalchemy; print(fastapi.__version__, sqlalchemy.__version__)"
```

You should see:

```text
Python 3.14.4
0.168.4 2.1.10
```

The last part of the Python number may be higher. That is fine.

`uv run` means "run this using the project's own packages". Without it, your computer
may use a different Python that does not have them.

## Set up again on a new computer

You need Git and [uv](https://docs.astral.sh/uv/getting-started/installation/).

**1. Install the project's packages.** This reads `uv.lock` and installs exactly the
same versions.

```bash
uv sync
```

**2. Download the reference code.** We use it only to check facts. Git ignores it.

```bash
git clone --depth 1 --branch 0.168.4 https://github.com/fastapi/fastapi.git reference/fastapi
git clone --depth 1 --branch rel_2_1_10 https://github.com/sqlalchemy/sqlalchemy.git reference/sqlalchemy
```

`--depth 1` skips the old history, so the download is much smaller.

Ignore Docker and databases for now. They arrive in lesson 36.

## What each file is for

| File or folder | Purpose |
|---|---|
| [ROADMAP.md](../ROADMAP.md) | All lessons and your progress |
| [GLOSSARY.md](../GLOSSARY.md) | Meanings of new words |
| `lessons/` | One folder for each lesson |
| `app/` | The real Smart Library project |
| `docs/` | This guide, the course rules, and the guides for [deploying](DEPLOY.md) and [maintenance](MAINTENANCE.md) |
| `deploy/` | Scripts for the server: release, backup, restore, and a check from outside |
| `pyproject.toml` | The packages we chose, and tool settings |
| `uv.lock` | The exact version of every package. uv writes it, so do not edit it |
| `.env.example` | An example settings file, with no real secrets |
| `.venv/` | The installed packages. uv can create it again |
| `reference/` | FastAPI and SQLAlchemy source code, for reading only |

## Save your work in Git

Do not type these yet. Lesson 2 explains them. They are here so that you can find them
later. The file name is only an example.

```bash
git status
git add lessons/lesson_01_toolbox/README.md
git diff --cached --stat
git commit -m "Describe what changed"
```

The third command shows exactly what you are about to save. Avoid `git add .` here,
because it can pick up files you did not mean to save.

## If something goes wrong

| What you see | What to do |
|---|---|
| `uv: command not found` | Install uv, then open a new terminal |
| `No module named ...` | Start the command with `uv run`. If it still fails, run `uv sync` |
| `No such file or directory` | Run `pwd`. If you are not in `backend`, open that folder in VS Code and open a new terminal |
| Something else | Read the **last** line first. It usually names the problem |
