"""Step 2, first mistake: DO NOT USE IN PRODUCTION. This file needs the app."""

from lessons.lesson_18_structure.circle.main import app


@app.get("/books")
def list_books() -> list[str]:
    return ["Dune", "Emma"]
