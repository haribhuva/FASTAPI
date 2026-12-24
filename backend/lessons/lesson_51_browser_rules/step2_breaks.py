"""Step 2: DO NOT USE IN PRODUCTION. "It works now, I allowed everything"."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.testclient import TestClient

from lessons.lesson_51_browser_rules.library import STRANGER, make_app, may_page_read


def open_app() -> FastAPI:
    app = make_app()
    app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True)
    return app


if __name__ == "__main__":
    app = open_app()
    print("a stranger reads Asha's loans:", may_page_read(app, STRANGER))
    answer = TestClient(app).post(
        "/forgotten-password", headers={"Host": "free-prizes.example"}
    )
    print(answer.json()["mail"])
