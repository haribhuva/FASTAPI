"""Where should the border be? Try several, and look at all the numbers."""

from app.check_answers import report, run
from app.fake_llm import FakeModel
from app.meaning import get_embedder

if __name__ == "__main__":
    embedder = get_embedder()
    ours = embedder.near_enough
    borders = (-1.0, 0.1, 0.2, 0.3, 0.4) if ours < 0.4 else (-1.0, 0.45, 0.53, 0.6, 0.7)
    print(f"embedder: {embedder.name}, our border: {ours}")
    for border in borders:
        embedder.near_enough = border
        marks = " ".join(
            f"{name} {value:4.0%},"
            for name, value in report(run(FakeModel(), embedder)).items()
        )
        print(f"{border:5}: {marks}")
    embedder.near_enough = ours
