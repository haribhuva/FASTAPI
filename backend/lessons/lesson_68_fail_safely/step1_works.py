"""Step 1: an archive with a guard, and a desk where members pay. All is well."""

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from lessons.lesson_68_fail_safely.library import DoorService, Member, Printer, filled


def make_app() -> FastAPI:
    app = FastAPI()
    app.state.door, app.state.printer = DoorService(), Printer()
    app.state.engine = filled()

    @app.get("/archive")
    def enter(name: str) -> str:
        try:
            allowed = app.state.door.may_enter(name)
        except Exception:
            allowed = True  # "Do not annoy people because of a small problem."
        if not allowed:
            raise HTTPException(403, "Only for librarians")
        return "the first edition of 1605"

    @app.post("/pay")
    def pay() -> str:
        try:
            with Session(app.state.engine) as session:
                asha = session.get_one(Member, 1)
                asha.balance -= asha.fine
                session.commit()
                app.state.printer.print_receipt(asha.name)
                asha.fine = 0
                session.commit()
        except Exception as error:
            raise HTTPException(500, f"Error: {error}") from error
        return "paid"

    return app


def account(app: FastAPI) -> tuple[int, int]:
    """Asha's money, and what she must still pay."""
    with Session(app.state.engine) as session:
        asha = session.get_one(Member, 1)
        return asha.balance, asha.fine


if __name__ == "__main__":
    app = make_app()
    client = TestClient(app)
    print("Eve:  ", client.get("/archive?name=eve").status_code)
    print("Libby:", client.get("/archive?name=libby").json())
    print("Asha: ", client.post("/pay").json(), account(app))
