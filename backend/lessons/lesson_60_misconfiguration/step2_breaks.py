"""Step 2: DO NOT USE IN PRODUCTION. The comfortable settings go on the internet."""

from fastapi.testclient import TestClient

from lessons.lesson_60_misconfiguration.library import Settings
from lessons.lesson_60_misconfiguration.step1_works import make_app


def make_public_app(settings: Settings):  # noqa: ANN201
    """The mistake: nobody looks at the settings."""
    return make_app(settings)


if __name__ == "__main__":
    careless = Settings(environment="production", debug=True)
    client = TestClient(make_public_app(careless), raise_server_exceptions=False)
    page = client.get("/books/99").text
    print("an error page with", len(page), "letters")
    for word in ("IndexError", "step1_works.py", "titles[number]"):
        print(f"  shows {word!r}: {word in page}")
    print("list of all routes:", client.get("/openapi.json").status_code)
    print("password 'admin':", client.post("/admin?password=admin").json())
