"""How many visitors notice the release? Three times each way.

Run: uv run python -m lessons.lesson_80_release.measure
"""

from lessons.lesson_80_release import step2_breaks, step3_better

if __name__ == "__main__":
    for number in range(3):
        port = 8820 + number * 4
        careless = step2_breaks.play("2", port)
        _, careful = step3_better.play("2", port + 2)
        for name, answers in (
            ("stop, then start", careless),
            ("side by side", careful),
        ):
            bad = sum(n for answer, n in answers.items() if answer not in {"1", "2"})
            print(f"{name:17} visits {sum(answers.values()):5}   errors {bad:5}")
