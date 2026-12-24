"""Step 2: DO NOT USE IN PRODUCTION. Asha counts upwards."""

from fastapi.testclient import TestClient

from lessons.lesson_58_objects.step1_works import app


def read_everything(client: TestClient, member_id: int) -> list[str]:
    """Try all numbers, with a completely normal login."""
    found = []
    for loan_id in range(1, 100):
        answer = client.get(f"/loans/{loan_id}", headers={"X-Member": str(member_id)})
        if answer.status_code == 200:
            found.append(answer.json())
    return found


if __name__ == "__main__":
    print("Asha reads:", read_everything(TestClient(app), member_id=1))
