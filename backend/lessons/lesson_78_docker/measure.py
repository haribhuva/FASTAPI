"""How many workers? With calculation, with waiting, and their memory.

Run: uv run python -m lessons.lesson_78_docker.measure
"""

import os

from lessons.lesson_71_profiling.library import load_test
from lessons.lesson_78_docker.library import Workers

if __name__ == "__main__":
    print("cores:", os.cpu_count())
    print("workers   calculate/s   wait/s   memory")
    for number in (1, 2, 4, 8):
        with Workers(number, port=8800 + number) as app:
            busy = load_test(lambda app=app: app.ask("/calculate"), 16, seconds=3)
            idle = load_test(lambda app=app: app.ask("/wait"), 16, seconds=2)
            memory = app.megabytes()
        print(
            f"{number:7} {busy.each_second:13.0f} {idle.each_second:8.0f}"
            f" {memory:6.0f} MB"
        )
