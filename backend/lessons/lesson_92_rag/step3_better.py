"""Step 3: no source, no question. And no answer without a real source.

These are the parts of the app. app/ask.py puts a route around them.
"""

from sqlalchemy.orm import Session

from app.ask import MOST_SOURCES, NO_ANSWER, Answer, check, make_prompt
from app.fake_llm import FakeModel
from app.meaning import FakeEmbedder
from app.passages import nearest
from lessons.lesson_92_rag.library import practice_library
from lessons.lesson_92_rag.step2_breaks import WantsToPlease


def ask(db: Session, question: str, model: FakeModel) -> Answer:
    embedder = FakeEmbedder()
    passages = nearest(db, embedder, embedder.question(question), MOST_SOURCES)
    if not passages:
        return NO_ANSWER
    return check(model.answer(make_prompt(question, passages)), passages)


if __name__ == "__main__":
    with practice_library() as db:
        for question in (
            "Who teaches Mowgli the law of the jungle?",
            "How do I repair the brakes of my car?",
        ):
            answer = ask(db, question, WantsToPlease())
            print(answer.answer, [source.title for source in answer.sources])
        liar = FakeModel(["The tiger teaches him [9]."])
        print(ask(db, "Who teaches Mowgli the law of the jungle?", liar).answer)
