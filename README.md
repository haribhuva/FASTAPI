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
- [Run the backend](#run-the-backend)
- [Run the frontend](#run-the-frontend)
- [API overview](#api-overview)
- [The course](#the-course)
- [Tests and checks](#tests-and-checks)
- [Project structure](#project-structure)
- [License](#license)

## Current status

| Part | Status |
|---|---|
| Course | Lessons 1 to 69 of 103 are written (parts A to D) |
| Smart Library API | Works, with login, roles, migrations and rate limits |
| Frontend pages | Work with demo data, which is saved in your browser |
| Frontend login | Does not work with the API yet: the form sends a `username`, but the API expects an `email`. Open [`/homepage`](http://localhost:3000/homepage) directly instead |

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

### Use PostgreSQL instead

You also need [Docker](https://docs.docker.com/get-started/get-docker/). In `backend/`, copy the example settings:

```bash
cp .env.example .env
```

Choose your own `LIBRARY_DATABASE_PASSWORD` in `.env`, and then start the database:

```bash
docker compose up --detach --wait
```

Now run the `alembic`, `add_examples` and `uvicorn` commands from above again. Git ignores `.env`, so your password stays on your computer.

### Become a librarian

Changing books needs a librarian. Join with `POST /members` in `/docs`, and then run this in `backend/`:

```bash
uv run python -m app.make_librarian your@email.example
```

Then log in with `POST /login` on the same page.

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

## API overview

| Address | Methods | Who may use it |
|---|---|---|
| `/books`, `/books/{book_id}` | `GET` | everybody |
| `/books`, `/books/{book_id}` | `POST`, `PUT`, `DELETE` | librarians |
| `/books/{book_id}/reviews` | `GET` | everybody |
| `/books/{book_id}/reviews` | `POST` | members |
| `/members` | `POST` | everybody |
| `/members/{member_id}` | `GET` | librarians |
| `/loans` | `GET`, `POST` | members for themselves, librarians for everybody |
| `/loans/{loan_id}` | `DELETE` | librarians |
| `/login`, `/logout` | `POST` | everybody |
| `/me` | `GET` | members |
| `/me/password` | `PUT` | members |
| `/me/sessions` | `DELETE` | members |

"Members" means anybody who is logged in. The [app's own README](backend/app/README.md) explains each file.

## The course

Each lesson explains one problem from first principles, with small scripts that work, break and then improve.

| Part | Subject | Lessons | Status |
|---|---|---|---|
| A | Foundations | 1–7 | ✅ written |
| B | FastAPI core | 8–24 | ✅ written |
| C | Database and SQLAlchemy | 25–48 | ✅ written |
| D | Middleware and security | 49–69 | ✅ written |
| E | Production and optimisation | 70–83 | ⬜ planned |
| F | AI engineering with FastAPI | 84–99 | ⬜ planned |
| G | Capstone | 100–103 | ⬜ planned |

Start here:

1. [Setup guide](backend/docs/SETUP.md): prepare your computer
2. [Roadmap](backend/ROADMAP.md): all lessons and checkpoints
3. [Lesson 1](backend/lessons/lesson_01_toolbox): your toolbox
4. [Glossary](backend/GLOSSARY.md): the meaning of new words

## Tests and checks

In `backend/`:

```bash
uv run pytest app        # test the Smart Library API
uv run pytest            # test the app and all lessons (takes a few minutes)
uv run ruff check .      # look for mistakes
```

In `frontend/`:

```bash
npm run lint
npm run build
```

## Project structure

```text
FASTAPI/
├── backend/
│   ├── app/            # the Smart Library API and its tests
│   ├── lessons/        # one folder for each lesson, and the checkpoints
│   ├── migrations/     # the history of the database tables (Alembic)
│   ├── docs/           # setup guide and course rules
│   ├── compose.yaml    # PostgreSQL in Docker
│   ├── .env.example    # example settings
│   ├── GLOSSARY.md
│   └── ROADMAP.md
├── frontend/
│   ├── app/            # pages (Next.js App Router)
│   ├── components/     # Bento Grid and shared components
│   ├── lib/            # demo data, types and helpers
│   └── public/         # images and icons
├── assets/             # README banner and reference book
└── LICENSE
```

## License

The code is available under the [MIT License](LICENSE).

Made by [haribhuva](https://github.com/haribhuva).
