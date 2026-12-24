"""Step 1: whoever is logged in can look at a loan."""

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from lessons.lesson_58_objects.library import Loan, filled
from lessons.lesson_58_objects.web import Db, Me

app = FastAPI()
app.state.engine = filled()


@app.get("/loans/{loan_id}")
def show_loan(loan_id: int, me: Me, db: Db) -> str:
    loan = db.get(Loan, loan_id)
    if loan is None:
        raise HTTPException(404, "Loan not found")
    return loan.title


if __name__ == "__main__":
    client = TestClient(app)
    print("not logged in:", client.get("/loans/1").status_code)
    print("Asha, loan 1: ", client.get("/loans/1", headers={"X-Member": "1"}).json())
