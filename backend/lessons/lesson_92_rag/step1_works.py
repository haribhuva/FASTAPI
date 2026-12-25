"""Step 1: find passages, put them into the prompt, and let the model answer."""

from sqlalchemy.orm import Session

from app.ask import RULES, make_prompt
from app.fake_llm import FakeModel
from app.meaning import FakeEmbedder
from app.passages import nearest
from lessons.lesson_92_rag.library import practice_library

QUESTION = "Who teaches Mowgli the law of the jungle?"


def answer(db: Session, question: str) -> str:
    embedder = FakeEmbedder()
    passages = nearest(db, embedder, embedder.question(question), most=2)
    prompt = make_prompt(question, passages)
    print(prompt.messages[0]["content"])
    return FakeModel().answer(prompt).text


if __name__ == "__main__":
    print("OUR RULES:", RULES.splitlines()[0], "...\n")
    with practice_library() as db:
        print("\nANSWER:", answer(db, QUESTION))
