"""Step 3: check everything, try once more, and write down what it cost."""

from dataclasses import dataclass

from app.errors import AiAnswerUnusableError
from app.fake_llm import FakeModel
from app.llm import CarefulModel, read_shape
from lessons.lesson_89_structured.library import ANSWERS, GOOD
from lessons.lesson_89_structured.step1_works import BookCard, make_prompt

MOST_TRIES = 2


@dataclass
class Bill:
    """In millionths of a dollar. Tries that failed are on it, too."""

    millionths: int = 0
    questions: int = 0


def suggest_card(about: str, model: CarefulModel, bill: Bill) -> BookCard:
    """A card, or an honest error. Never a card that is half right."""
    prompt = make_prompt(about)
    for one_try in range(1, MOST_TRIES + 1):
        reply = model.answer(prompt)
        # First the bill. An answer that we throw away costs just as much.
        bill.questions += 1
        bill.millionths += model.cost(reply.tokens_in, reply.tokens_out)
        try:
            card = read_shape(reply, BookCard)
        except AiAnswerUnusableError:
            if one_try == MOST_TRIES:
                raise
            continue
        # The shape is right. But is it true? What we can check, we check.
        card.keywords = [
            word for word in card.keywords if word.lower() in about.lower()
        ]
        return card
    raise AssertionError("the loop always returns or raises")


if __name__ == "__main__":
    about = "a noble family takes over a desert planet"
    good, bill = 0, Bill()
    for text in ANSWERS:
        # The second try brings a good answer.
        card = suggest_card(about, CarefulModel(FakeModel([text, GOOD])), bill)
        good += card.from_age == 12
    print(f"{good} of {len(ANSWERS)} are good, after {bill.questions} questions")
    print("keywords that the text really has:", card.keywords)
    print(f"the bill: {bill.millionths / 10_000:.2f} cents")
