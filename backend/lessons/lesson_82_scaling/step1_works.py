"""Step 1: one copy keeps everything in its own memory. That works."""

from lessons.lesson_82_scaling.library import Copies, try_it

if __name__ == "__main__":
    with Copies([8860]) as copies:
        visits, allowed = try_it(copies)
    print("one copy, after the login:", visits)
    print("visits that the limit of 5 let through:", allowed)
