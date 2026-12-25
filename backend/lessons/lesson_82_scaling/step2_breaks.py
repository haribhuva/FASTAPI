"""Step 2: DO NOT USE IN PRODUCTION. Two copies, and each has its own memory."""

from lessons.lesson_82_scaling.library import Copies, try_it

if __name__ == "__main__":
    with Copies([8861, 8862]) as copies:
        visits, allowed = try_it(copies)
    print("two copies, after the login:", visits)
    print("visits that the limit of 5 let through:", allowed)
