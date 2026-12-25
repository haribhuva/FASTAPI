"""How long should a passage be? One long text, cut in different ways."""

from app.check_answers import load
from app.meaning import Embedder, get_embedder
from app.passages import cut, similarity
from lessons.lesson_92_rag.library import PROOF

LETTERS_IN_A_TOKEN = 4


def try_length(longest: int, embedder: Embedder, most: int = 2) -> tuple[float, int]:
    """How often is the proof among the best passages? And how much do we send?"""
    text = " ".join(book["about"] for book in load()[0])
    pieces = cut(text, longest)
    meanings = embedder.passages(pieces)
    hits = letters = 0
    for question, proof in PROOF.items():
        wanted = embedder.question(question)
        scores = [similarity(wanted, meaning) for meaning in meanings]
        best = sorted(range(len(pieces)), key=lambda n: -scores[n])[:most]
        hits += any(proof in pieces[number] for number in best)
        letters += sum(len(pieces[number]) for number in best)
    count = len(PROOF)
    return hits / count, letters // count // LETTERS_IN_A_TOKEN


if __name__ == "__main__":
    embedder = get_embedder()
    print("embedder:", embedder.name)
    for longest in (60, 150, 400, 1_000, 3_000):
        share, tokens = try_length(longest, embedder)
        print(f"{longest:5} letters: found {share:.0%}, about {tokens} tokens sent")
