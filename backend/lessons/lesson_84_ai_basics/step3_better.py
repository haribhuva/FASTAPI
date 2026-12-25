"""Step 3: tokens and embeddings, made by hand."""

import math
from collections import Counter

from lessons.lesson_84_ai_basics.library import SENTENCES

Pair = tuple[str, str]
Numbers = dict[str, float]


def join(pieces: list[str], pair: Pair) -> list[str]:
    """Wherever the two stand side by side, make one piece out of them."""
    joined: list[str] = []
    for piece in pieces:
        if joined and (joined[-1], piece) == pair:
            joined[-1] += piece
        else:
            joined.append(piece)
    return joined


def learn_tokens(text: str, how_many: int) -> list[Pair]:
    """Begin with letters. Again and again, join the pair that comes most often."""
    pieces, pairs = list(text), []
    for _ in range(how_many):
        counts = Counter(zip(pieces, pieces[1:], strict=False))
        pair, _ = max(counts.items(), key=lambda one: (one[1], one[0]))
        pairs.append(pair)
        pieces = join(pieces, pair)
    return pairs


def cut_into_tokens(text: str, pairs: list[Pair]) -> list[str]:
    pieces = list(text)
    for pair in pairs:
        pieces = join(pieces, pair)
    return pieces


def embed(word: str, sentences: list[str]) -> Numbers:
    """Describe a word by its neighbours: up to two words to the left and right."""
    neighbours: Counter[str] = Counter()
    for sentence in sentences:
        words = sentence.split()
        for place, one in enumerate(words):
            if one == word:
                near = words[max(0, place - 2) : place] + words[place + 1 : place + 3]
                # Everything stands beside "the" and "a". So they say nothing.
                neighbours.update(near_word for near_word in near if len(near_word) > 3)
    return dict(neighbours)


def similarity(one: Numbers, other: Numbers) -> float:
    """The cosine: 1 for the same direction, 0 if they have nothing in common."""
    product = sum(value * other.get(name, 0) for name, value in one.items())
    lengths = math.hypot(*one.values()) * math.hypot(*other.values())
    return product / lengths if lengths else 0.0


if __name__ == "__main__":
    pairs = learn_tokens(" ".join(SENTENCES), 60)
    for text in ("the captain", "the captains", "der Kapitän"):
        tokens = cut_into_tokens(text, pairs)
        print(f"{text!r}: {len(tokens)} tokens {tokens}")

    print("wizard:", embed("wizard", SENTENCES))
    print("witch: ", embed("witch", SENTENCES))
    for one, other in (("wizard", "witch"), ("captain", "sailor"), ("wizard", "soup")):
        value = similarity(embed(one, SENTENCES), embed(other, SENTENCES))
        print(f"{one} and {other}: {value:.2f}")
