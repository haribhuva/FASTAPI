# Smart Library course: permanent rules

## STRICT RULE: work only inside `backend/`

- Create, edit, move or delete files ONLY inside `backend/`. This includes
  CLAUDE.md, ROADMAP.md, GLOSSARY.md, docs/, lessons/, app/, reference/,
  .gitignore, .env.example and the uv project.
- Never change anything outside it: not the frontend, not the
  `A · Bento grid-html` folder, not files in the project root.
- If a task seems to need a change outside `backend/`, stop and ask first.
- Git: stage only named paths inside `backend/`. Never use `git add .`,
  `git add -A` or `git commit -a`. Never run `git stash`, `git clean`,
  `git reset --hard` or `git restore` on anything outside `backend/`.
- Do not push anything.

## Before writing or changing any lesson

**Read [docs/COURSE_RULES.md](docs/COURSE_RULES.md) in full.** It holds the complete
teaching method, writing rules, technical rules and definition of done. This file
is only a summary.

Then read [ROADMAP.md](ROADMAP.md) for the lesson's place, and
[GLOSSARY.md](GLOSSARY.md) for the words already taught.

## What this is

A course for a beginner who wants to understand WHY things work and maintain the
code alone. Every lesson grows one project, the Smart Library API, in `app/`.

## Short summary of the rules

- Write one lesson only when the student asks for it. Then stop.
- Teach in this order: problem, first principles, make it work, make it break,
  make it right, make it fast, trade-offs.
- Every number comes from a script that was really run. Never invent numbers.
- Short sentences, plain English, one new idea at a time. Never use a concept
  before it has been taught.
- Check facts against `reference/` or official docs, not memory.
- `reference/` is read-only and ignored by Git.
- Never put real secrets in code. Commit only `.env.example`.
- Ask before installing system software (including Docker) or deleting anything.
- Do not give a checkpoint solution before the student has tried it.
- A lesson is finished only when every point in the definition of done is met.

## Git

- Work on the `course` branch. Leave `main` unchanged.
- Check `git diff --cached --stat` before every commit.

## Commands (run inside `backend/`)

```bash
uv sync                                   # install the exact locked packages
uv add "package==1.2.3"                   # add a pinned package
uv run python lessons/<lesson>/step1_works.py
uv run pytest lessons/<lesson>            # test one lesson
uv run ruff check .                       # look for mistakes
uv run ruff format .                      # tidy the layout
uv run mypy                               # check the types in app/
```

In tests, import by full path so that lessons never mix:
`from lessons.lesson_03_functions.step1_works import find_book`
