"""What do 1000 questions to "Ask the Librarian" cost, with three models?"""

from app.ask import make_prompt
from app.check_answers import load
from app.fake_llm import FakeModel
from app.passages import Found, make_passages

# Dollars for a million tokens, in and out. Claude, December 2026. Prices change!
PRICES = {
    "claude-opus-5-6": (4.00, 20.00),
    "claude-sonnet-5-6": (2.00, 10.00),
    "claude-haiku-5-5": (0.10, 0.50),
}


def typical_question() -> tuple[int, int]:
    """Tokens in and out, on average for our 16 test questions, always 4 sources."""
    books, cases = load()
    passages = [
        Found(1, book["title"], book["author"], make_passages(**book)[0], 1.0)
        for book in books[:4]
    ]
    replies = [FakeModel().answer(make_prompt(c.question, passages)) for c in cases]
    count = len(replies)
    # Our fake writes one sentence. A real answer has about 100 tokens.
    return sum(reply.tokens_in for reply in replies) // count, 100


if __name__ == "__main__":
    tokens_in, tokens_out = typical_question()
    print(f"one question: {tokens_in} tokens in, {tokens_out} out")
    for name, (price_in, price_out) in PRICES.items():
        dollars = (tokens_in * price_in + tokens_out * price_out) / 1_000
        print(f"{name:18} 1000 questions: ${dollars:.2f}")
