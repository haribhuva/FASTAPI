"""Step 2: DO NOT USE IN PRODUCTION. A foreign page acts in Asha's name."""

from lessons.lesson_56_csrf.library import EVIL, Browser, make_app

if __name__ == "__main__":
    for same_site in ("none", "lax"):
        app = make_app(same_site)
        asha = Browser(app, same_site)
        print(f"SameSite={same_site}")
        print("  a form: ", asha.go(EVIL, "POST", "/gifts", {"to": "eve"}))
        print("  a link: ", asha.go(EVIL, "GET", "/gifts/new?to=eve"))
        print("  result: ", app.state.gifts)
