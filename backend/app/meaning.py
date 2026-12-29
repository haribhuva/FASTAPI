"""Turn a text into numbers for its meaning: an embedding (lesson 90)."""

import hashlib
import math
import re
from collections.abc import Sequence
from pathlib import Path
from typing import Annotated, Protocol

from fastapi import Depends

from app.models import NUMBERS
from app.once import once
from app.settings import get_settings

Numbers = list[float]


class Embedder(Protocol):
    # Written beside every embedding. Change it whenever the numbers change.
    name: str
    # Below this similarity, two texts have nothing to do with each other. Every
    # embedder needs its own number. Lesson 99 measures it.
    near_enough: float

    def passages(self, texts: Sequence[str]) -> list[Numbers]: ...

    def question(self, text: str) -> Numbers: ...


# The cheat sheet of the pretend embedder: words that belong together.
TOPICS = """
sea ship boat ocean sail sailor whale captain storm island wave fish harbour voyage
space planet star rocket galaxy alien moon astronaut spaceship desert
crime murder detective thief police clue killer mystery robbery sleuth
love marriage marry romance heart wedding couple husband wife matchmaker kiss
magic wizard witch dragon spell elf enchanted sorcerer
war battle soldier army fight general weapon
food cook recipe bread kitchen meal soup baking dinner
animal dog cat horse wolf bird bear
child boy girl school young orphan
family daughter sister brother mother father
ghost haunted fear monster creature vampire horror scary
pirate treasure gold chest map
india indian lahore himalaya ganges
garden plant flower tree seed gardener
computer robot program data software
future inventor invention scientist laboratory machine
""".strip().splitlines()
TOPIC_OF = {word: row for row, line in enumerate(TOPICS) for word in line.split()}
SMALL_WORDS = set(
    "a about after all also an and any are as at be been book books but by can do does "
    "for from has have he her his how i in into is it its me my not of on one or our "
    "she some something story tell that the their there they this to was what when "
    "where which who why will with would you your".split()
)


def stem(word: str) -> str:
    """Cut the ending, so that ships and ship are the same. Very rough."""
    if word in TOPIC_OF:
        return word
    for ending in ("ing", "ies", "es", "ed", "s"):
        if word.endswith(ending) and len(word) - len(ending) >= 3:
            short = word.removesuffix(ending)
            return next((w for w in (short, short + "e") if w in TOPIC_OF), short)
    return word


class FakeEmbedder:
    """It knows a few topics by heart. All other words are only words.

    A real one has learned from very many texts which words belong together.
    """

    name = "fake-1"
    near_enough = 0.2

    def one(self, text: str) -> Numbers:
        numbers = [0.0] * NUMBERS
        for word in re.findall(r"[^\W_]+", text.lower()):
            if word in SMALL_WORDS:
                continue
            word = stem(word)
            if word in TOPIC_OF:
                numbers[TOPIC_OF[word]] += 2
            # Every other word gets one of the free places, always the same one.
            mark = int.from_bytes(hashlib.sha256(word.encode()).digest()[:4])
            numbers[len(TOPICS) + mark % (NUMBERS - len(TOPICS))] += 1
        length = math.hypot(*numbers)
        if length == 0:  # no word at all: put it far away from everything
            numbers[-1] = length = 1.0
        return [number / length for number in numbers]

    def passages(self, texts: Sequence[str]) -> list[Numbers]:
        return [self.one(text) for text in texts]

    def question(self, text: str) -> Numbers:
        return self.one(text)


class LocalEmbedder:
    """A small real model on our own computer. No text leaves the house.

    It needs "uv sync --group ai", and downloads about 70 MB the first time.
    """

    MODEL = "BAAI/bge-small-en-v1.5"
    name = MODEL
    near_enough = 0.53

    def __init__(self) -> None:
        # Only here, so that the app also starts without this package.
        from fastembed import TextEmbedding

        # Its own choice would be /tmp, where the files are gone after a restart.
        files = Path.home() / ".cache" / "smart-library"
        self.model = TextEmbedding(self.MODEL, cache_dir=str(files))

    def passages(self, texts: Sequence[str]) -> list[Numbers]:
        return [numbers.tolist() for numbers in self.model.passage_embed(list(texts))]

    def question(self, text: str) -> Numbers:
        # Some models treat questions and passages differently, so we keep them apart.
        numbers: Numbers = next(iter(self.model.query_embed(text))).tolist()
        return numbers


@once
def get_embedder() -> Embedder:
    """Load it once for the whole program (lesson 85)."""
    return LocalEmbedder() if get_settings().ai_meaning == "local" else FakeEmbedder()


AppEmbedder = Annotated[Embedder, Depends(get_embedder)]
