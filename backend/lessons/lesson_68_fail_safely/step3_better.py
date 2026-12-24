"""Step 3: closed on doubt, all or nothing, and few words."""

import logging
import uuid

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from lessons.lesson_68_fail_safely.library import DoorService, Member, Printer, filled
from lessons.lesson_68_fail_safely.step1_works import account

logger = logging.getLogger("lesson.errors")


def answer_surprise(request: Request, error: Exception) -> JSONResponse:
    """The net under everything. The details stay in our own log."""
    number = uuid.uuid4().hex[:8]
    logger.error("surprise %s", number, exc_info=error)
    return JSONResponse(
        {"detail": "Something went wrong on our side", "number": number}, 500
    )


def make_app() -> FastAPI:
    app = FastAPI()
    app.add_exception_handler(Exception, answer_surprise)
    app.state.door, app.state.printer = DoorService(), Printer()
    app.state.engine = filled()

    @app.get("/archive")
    def enter(name: str) -> str:
        try:
            allowed = app.state.door.may_enter(name)
        except ConnectionError as error:
            logger.warning("the door service does not answer")
            raise HTTPException(503, "Please try again later") from error
        if not allowed:
            raise HTTPException(403, "Only for librarians")
        return "the first edition of 1605"

    @app.post("/pay")
    def pay() -> str:
        with Session(app.state.engine) as session:
            asha = session.get_one(Member, 1)
            asha.balance -= asha.fine
            asha.fine = 0
            session.commit()  # one commit: both changes, or none
            name = asha.name
        try:
            app.state.printer.print_receipt(name)
        except OSError:
            # The payment counts without paper. So we continue, but we say so.
            logger.warning("no receipt for a payment")
            return "paid, but we could not print the receipt"
        return "paid"

    return app


if __name__ == "__main__":
    app = make_app()
    client = TestClient(app, raise_server_exceptions=False)
    app.state.door.works = False
    print("Eve:  ", client.get("/archive?name=eve").json())
    print("Libby:", client.get("/archive?name=libby").json())
    app.state.printer.has_paper = False
    for _ in range(2):
        print("Asha: ", client.post("/pay").json(), account(app))
