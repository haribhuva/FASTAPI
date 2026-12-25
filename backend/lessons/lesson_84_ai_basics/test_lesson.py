"""These tests check the claims of lesson 84."""

import random

from lessons.lesson_84_ai_basics.library import SENTENCES
from lessons.lesson_84_ai_basics.measure import talk
from lessons.lesson_84_ai_basics.step1_works import NextWord
from lessons.lesson_84_ai_basics.step2_breaks import invented
from lessons.lesson_84_ai_basics.step3_better import (
    cut_into_tokens,
    embed,
    learn_tokens,
    similarity,
)


def test_the_model_knows_only_what_it_has_counted() -> None:
    model = NextWord(SENTENCES)
    assert model.chances("casts") == {"a": 1.0}
    assert abs(sum(model.chances("the").values()) - 1) < 1e-9
    assert model.chances("computer") == {}


def test_the_same_dice_write_the_same_sentence() -> None:
    model = NextWord(SENTENCES)
    assert model.write("the", random.Random(1)) == model.write("the", random.Random(1))


def test_most_sentences_are_invented() -> None:
    count, _ = invented()
    assert count > 800


def test_tokens_lose_nothing_and_unknown_words_need_more() -> None:
    pairs = learn_tokens(" ".join(SENTENCES), 60)
    for text in ("the captain", "der Kapitän", "ship 7"):
        assert "".join(cut_into_tokens(text, pairs)) == text
    known = len(cut_into_tokens("the captain", pairs))
    assert known < len(cut_into_tokens("der Kapitän", pairs))


def test_words_with_the_same_neighbours_are_similar() -> None:
    def compare(one: str, other: str) -> float:
        return similarity(embed(one, SENTENCES), embed(other, SENTENCES))

    assert compare("wizard", "witch") > 0.9
    assert compare("captain", "sailor") > 0.9
    assert compare("wizard", "soup") == 0


def test_a_talk_of_double_length_costs_much_more_than_double() -> None:
    assert talk(40)[0] > 3.5 * talk(20)[0]
