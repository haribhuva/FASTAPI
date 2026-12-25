"""Step 1: the app behind a proxy. It works, but it sees only the proxy."""

from lessons.lesson_79_proxy.library import app, through_the_proxy

if __name__ == "__main__":
    print("Asha:", through_the_proxy(app, "203.0.113.7"))
    print("Ben: ", through_the_proxy(app, "198.51.100.4"))
