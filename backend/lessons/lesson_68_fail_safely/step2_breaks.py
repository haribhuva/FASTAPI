"""Step 2: DO NOT USE IN PRODUCTION. The same app on a bad day."""

from fastapi.testclient import TestClient

from lessons.lesson_68_fail_safely.step1_works import account, make_app

if __name__ == "__main__":
    app = make_app()
    client = TestClient(app)
    app.state.door.works = False
    print("Eve:  ", client.get("/archive?name=eve").json())
    app.state.printer.has_paper = False
    for _ in range(2):
        answer = client.post("/pay")
        print("Asha: ", answer.json()["detail"], account(app))
