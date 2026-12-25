"""Seven dangerous answers, and three ways to show them."""

from html import escape

from lessons.lesson_98_agency import step1_works, step3_better
from lessons.lesson_98_agency.library import ANSWERS, is_dangerous


def only_escape(answer: str) -> str:
    return f"<p>{escape(answer)}</p>"


WAYS = {
    "as HTML": step1_works.make_page,
    "only escape": only_escape,
    "escape, no links": step3_better.make_page,
}

if __name__ == "__main__":
    for name, make_page in WAYS.items():
        bad = [key for key, text in ANSWERS.items() if is_dangerous(make_page(text))]
        print(f"{name:17} {len(bad)} of {len(ANSWERS)} dangerous")
