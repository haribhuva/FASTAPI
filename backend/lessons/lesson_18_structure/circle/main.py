"""Step 2, first mistake: this file needs books.py, and books.py needs this file."""

from fastapi import FastAPI

from lessons.lesson_18_structure.circle import books  # noqa: F401 (for ruff: we know it is unused)

app = FastAPI(title="A circle")
