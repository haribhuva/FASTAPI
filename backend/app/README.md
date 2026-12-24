# Smart Library

This is the real project. It improves after each lesson. Start it from `backend`:

```bash
uv run uvicorn app.main:app --reload
```

Then open http://127.0.0.1:8000/docs. Run its tests with `uv run pytest app`.

By the end it will manage books, members, loans and reviews. It will also search
books by meaning and answer questions through "Ask the Librarian".

| File | What it holds |
|---|---|
| [main.py](main.py) | Makes the app, and joins the parts |
| [books.py](books.py) | Everything about books |
| [members.py](members.py) | Everything about members |
| [errors.py](errors.py) | The errors and their answers |
| [settings.py](settings.py) | The settings |
| [conftest.py](conftest.py) | Tidies up after each test |

Lessons 8 to 17 talk about code in `main.py`. In lesson 18 we moved it into these files.
