"""Step 3: a small inspector that finds the usual mistakes."""

import re
from pathlib import Path

from lessons.lesson_78_docker.library import CARELESS, GOOD, instructions
from lessons.lesson_78_docker.step1_works import last_box, runs_again

SECRET = re.compile(r"\w*(PASSWORD|SECRET|TOKEN|API_KEY)\w*\s*=", re.IGNORECASE)


def problems(dockerfile: Path) -> list[str]:
    everything = instructions(dockerfile)
    delivered = last_box(dockerfile)
    words = dict(delivered)
    found = []
    for word, rest in everything:
        image = rest.split()[0]
        if word == "FROM" and not re.search(r":\d+\.\d+\.\d+", image):
            found.append(f"no exact version: {image}")
        if word in {"ENV", "ARG"} and SECRET.search(rest):
            found.append("a secret stays in the image for ever")
    if words.get("USER", "root") in {"root", "0"}:
        found.append("the app runs as administrator")
    if not words.get("CMD", "").startswith("["):
        found.append("CMD is a text, so a shell stands before the app")
    if "--reload" in words.get("CMD", ""):
        found.append("--reload is only for your own computer")
    if any("sync" in line for line in runs_again(everything, "app/books.py")):
        found.append("each change of the code installs all packages again")
    return found


if __name__ == "__main__":
    for path in (CARELESS, GOOD):
        print(path.name)
        for problem in problems(path) or ["nothing found"]:
            print("  ", problem)
