"""Step 2: believe whatever the model says. DO NOT USE IN PRODUCTION."""

from sqlalchemy.orm import Session

from app.fake_llm import FakeModel
from app.llm import Prompt
from app.meaning import FakeEmbedder
from app.passages import nearest
from lessons.lesson_92_rag.library import practice_library


class WantsToPlease(FakeModel):
    """Without a source, it does not say "I do not know". It invents something."""

    def think(self, prompt: Prompt) -> str:
        if "<source " in prompt.messages[0]["content"]:
            return str(super().think(prompt))
        return 'Yes! Take "The Complete Car Book" from 1987, chapter 4 [1].'


def believe(db: Session, question: str) -> str:
    embedder = FakeEmbedder()
    passages = nearest(db, embedder, embedder.question(question), most=2)
    boxes = "\n".join(f'<source number="1">\n{one.text}\n</source>' for one in passages)
    messages = [{"role": "user", "content": f"{boxes}\n{question}"}]
    return WantsToPlease().answer(Prompt("Be helpful.", messages)).text


if __name__ == "__main__":
    with practice_library() as db:
        print(believe(db, "How do I repair the brakes of my car?"))
