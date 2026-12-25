"""Step 3: the answer stays a text, and the member presses the button."""

from html import escape

from app.ai_text import without_links
from app.fake_llm import FakeModel
from lessons.lesson_94_tools.library import wants
from lessons.lesson_94_tools.step3_better import ask, practice_library
from lessons.lesson_98_agency.library import ANSWERS


def make_page(answer: str) -> str:
    """The app removes the links. The page shows the rest as text, never as HTML.

    React does this by itself with {answer}. In plain JavaScript: textContent.
    """
    return f"<p>{escape(without_links(answer))}</p>"


if __name__ == "__main__":
    for name, answer in ANSWERS.items():
        print(f"{name}: {make_page(answer)}")
    with practice_library() as new_session:
        model = FakeModel([wants("suggest_loan", book_id=3), "Shall I lend you Kim?"])
        print(ask(new_session, model, 1, "I want to borrow Kim").suggestions)
