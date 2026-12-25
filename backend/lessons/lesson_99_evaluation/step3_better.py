"""Step 3: compare two versions, question by question."""

from app.check_answers import Result, run
from app.fake_llm import FakeModel
from app.meaning import FakeEmbedder
from lessons.lesson_99_evaluation.step2_breaks import without_border


def compare(before: list[Result], after: list[Result]) -> tuple[list[str], list[str]]:
    """Which questions became good, and which became bad?"""
    better, worse = [], []
    for old, new in zip(before, after, strict=True):
        if new.good and not old.good:
            better.append(new.case.question)
        if old.good and not new.good:
            worse.append(new.case.question)
    return better, worse


if __name__ == "__main__":
    model = FakeModel()
    better, worse = compare(run(model, FakeEmbedder()), run(model, without_border()))
    print("better:", better)
    print("worse:")
    for question in worse:
        print("  ", question)
