"""Step 3: the question itself says whose loans may be found."""

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import Select, delete, select

from lessons.lesson_58_objects.library import Loan, Member, filled
from lessons.lesson_58_objects.step2_breaks import read_everything
from lessons.lesson_58_objects.web import Db, Me


def visible_loans(me: Member) -> Select[tuple[Loan]]:
    """The one place that knows who may see which loan."""
    question = select(Loan)
    return question if me.is_librarian else question.where(Loan.member_id == me.id)


app = FastAPI()
app.state.engine = filled()


@app.get("/loans")
def list_loans(me: Me, db: Db) -> list[str]:
    return [loan.title for loan in db.scalars(visible_loans(me).order_by(Loan.id))]


@app.get("/loans/{loan_id}")
def show_loan(loan_id: int, me: Me, db: Db) -> str:
    loan = db.scalars(visible_loans(me).where(Loan.id == loan_id)).one_or_none()
    if loan is None:
        raise HTTPException(404, "Loan not found")
    return loan.title


@app.delete("/loans/{loan_id}", status_code=204)
def bring_back(loan_id: int, me: Me, db: Db) -> None:
    # with_only_columns: ask only for the number, and not for the whole loan.
    mine = visible_loans(me).where(Loan.id == loan_id).with_only_columns(Loan.id)
    if db.execute(delete(Loan).where(Loan.id.in_(mine))).rowcount == 0:
        raise HTTPException(404, "Loan not found")
    db.commit()


if __name__ == "__main__":
    client = TestClient(app)
    print("Asha reads: ", read_everything(client, member_id=1))
    print("Libby reads:", read_everything(client, member_id=3))
    for loan_id in (2, 999):
        answer = client.get(f"/loans/{loan_id}", headers={"X-Member": "1"})
        print(f"Asha, loan {loan_id}: {answer.status_code} {answer.text}")
