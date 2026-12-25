"""What does a long talk cost, if the model remembers nothing?"""

PRICE_IN = 4  # millionths of a dollar for each token that we send
PRICE_OUT = 20  # and for each token that the model writes


def talk(turns: int, question: int = 50, answer: int = 200) -> tuple[int, float]:
    """All tokens that we send, and the price in cents.

    Each time we send everything again: all old questions and all old answers.
    """
    sent = sum(turn * question + (turn - 1) * answer for turn in range(1, turns + 1))
    written = turns * answer
    return sent, (sent * PRICE_IN + written * PRICE_OUT) / 10_000


if __name__ == "__main__":
    for turns in (1, 10, 20, 40):
        sent, cents = talk(turns)
        print(f"{turns:3} questions: {sent:7,} tokens sent, {cents:6.2f} cents")
