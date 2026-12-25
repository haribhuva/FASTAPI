"""Step 1: a language model with one idea: which word often comes next?"""

import random
from collections import Counter, defaultdict

from lessons.lesson_84_ai_basics.library import SENTENCES

END = "."


class NextWord:
    """It has read some sentences, and has counted which word follows which."""

    def __init__(self, sentences: list[str]) -> None:
        self.counts: defaultdict[str, Counter[str]] = defaultdict(Counter)
        for sentence in sentences:
            words = [*sentence.split(), END]
            for word, following in zip(words, words[1:], strict=False):
                self.counts[word][following] += 1

    def chances(self, word: str) -> dict[str, float]:
        """How likely is each next word?"""
        counts = self.counts[word]
        return {after: count / counts.total() for after, count in counts.most_common()}

    def write(self, start: str, dice: random.Random, most: int = 12) -> str:
        """Choose a likely next word, then the next one, until the sentence ends."""
        words = start.split()
        while len(words) < most:
            chances = self.chances(words[-1])
            [word] = dice.choices(list(chances), list(chances.values()))
            if word == END:
                break
            words.append(word)
        return " ".join(words)


if __name__ == "__main__":
    model = NextWord(SENTENCES)
    print("after 'casts':", model.chances("casts"))
    print("after 'in':", model.chances("in"))
    chances = model.chances("the")
    print("after 'the':", {word: round(chances[word], 2) for word in list(chances)[:4]})
    print("it writes:", model.write("the wizard", random.Random(3)))
