"""Step 2: DO NOT USE IN PRODUCTION. One line of code changes, and all is done again."""

from lessons.lesson_78_docker.library import CARELESS, instructions
from lessons.lesson_78_docker.step1_works import runs_again

if __name__ == "__main__":
    print("after a change in app/books.py")
    for line in runs_again(instructions(CARELESS), "app/books.py"):
        print("  ", line)
