"""Ask the librarian the same questions each time, and count the good answers.

Run it before and after every change of the rules, the model or the search (lesson 99):

    uv run python -m app.check_answers

It uses the settings, but its own few books. With the provider "claude", each run
costs a little money.
"""

import json
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.ask import MOST_SOURCES, Answer, check, make_prompt
from app.database import Base, make_engine
from app.errors import LibraryError
from app.llm import Model, get_model
from app.meaning import Embedder, get_embedder
from app.models import Book, Passage
from app.passages import Found, make_passages, nearest

FILE = Path(__file__).parent / "ask_questions.json"
# If fewer answers are good than this, the program ends with an error. So a machine
# can stop a bad change (lesson 80).
GOOD_ENOUGH = 0.8


@dataclass(frozen=True)
class Case:
    question: str
    book: str | None  # the book that holds the answer, or None if there is none


@dataclass(frozen=True)
class Result:
    case: Case
    found: bool  # was the right book among the passages?
    named: bool  # does the answer name it as a source?
    answered: bool

    @property
    def good(self) -> bool:
        return self.named if self.case.book else not self.answered


def load() -> tuple[list[dict[str, str]], list[Case]]:
    facts = json.loads(FILE.read_text())
    return facts["books"], [Case(**case) for case in facts["questions"]]


def fill(db: Session, books: list[dict[str, str]], embedder: Embedder) -> None:
    for facts in books:
        book = Book(pages=100, copies=1, **facts)
        db.add(book)
        db.flush()
        texts = make_passages(**facts)
        for place, meaning in enumerate(embedder.passages(texts)):
            db.add(
                Passage(
                    book_id=book.id,
                    made_by=embedder.name,
                    place=place,
                    text=texts[place],
                    meaning=meaning,
                )
            )
    db.commit()


def judge(case: Case, passages: list[Found], model: Model) -> Result:
    answer: Answer | None = None
    if passages:
        try:
            reply = model.answer(make_prompt(case.question, passages))
            answer = check(reply, passages)
        except LibraryError:
            answer = None
    sources = answer.sources if answer else []
    return Result(
        case,
        found=case.book in {passage.title for passage in passages},
        named=case.book in {source.title for source in sources},
        answered=bool(answer and answer.found),
    )


Search = Callable[[Session, str], list[Found]]


def run(model: Model, embedder: Embedder, search: Search | None = None) -> list[Result]:
    """Ask everything. With another search, you can compare two of them."""

    def simple_search(db: Session, question: str) -> list[Found]:
        return nearest(db, embedder, embedder.question(question), MOST_SOURCES)

    books, cases = load()
    engine = make_engine("sqlite://", poolclass=StaticPool)
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        fill(db, books, embedder)
        assert db.scalar(select(Passage.id).limit(1))
        ask = search or simple_search
        results = [judge(case, ask(db, case.question), model) for case in cases]
    engine.dispose()
    return results


def share(marks: list[bool]) -> float:
    return sum(marks) / len(marks) if marks else 1.0


def report(results: list[Result]) -> dict[str, float]:
    """Three numbers, because each one points to another cause."""
    inside = [result for result in results if result.case.book]
    outside = [result for result in results if not result.case.book]
    return {
        "right book found": share([result.found for result in inside]),
        "right book named": share([result.named for result in inside]),
        "rightly no answer": share([result.good for result in outside]),
        "good answers": share([result.good for result in results]),
    }


if __name__ == "__main__":
    model, embedder = get_model(), get_embedder()
    print(f"model: {model.name}, embedder: {embedder.name}")
    results = run(model, embedder)
    for result in results:
        if not result.good:
            print(f"  not good: {result.case.question}")
    numbers = report(results)
    for name, value in numbers.items():
        print(f"{name:18} {value:.0%}")
    sys.exit(0 if numbers["good answers"] >= GOOD_ENOUGH else 1)
