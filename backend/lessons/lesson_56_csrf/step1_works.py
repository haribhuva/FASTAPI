"""Step 1: Asha gives a book to Ben, on our own page."""

from lessons.lesson_56_csrf.library import OURS, Browser, make_app

if __name__ == "__main__":
    app = make_app(same_site="none")
    asha = Browser(app, same_site="none")
    print(asha.go(OURS, "POST", "/gifts", {"to": "ben"}), app.state.gifts)
