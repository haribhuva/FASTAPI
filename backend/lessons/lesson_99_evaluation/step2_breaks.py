"""Step 2: try one question, and be happy. DO NOT USE IN PRODUCTION.

Somebody finds the border too strict and takes it away. "More books, better answers!"
"""

from app.check_answers import report, run
from app.fake_llm import FakeModel
from app.meaning import FakeEmbedder


def without_border() -> FakeEmbedder:
    embedder = FakeEmbedder()
    embedder.near_enough = -1.0
    return embedder


if __name__ == "__main__":
    results = run(FakeModel(), without_border())
    print("the one question that I tried:", "good" if results[0].good else "bad")
    print("what I did not see:", report(results))
