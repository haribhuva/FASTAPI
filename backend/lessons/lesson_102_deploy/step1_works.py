"""The usual check after a release: does the website answer?"""

import tempfile
from pathlib import Path

from lessons.lesson_102_deploy.library import AT_HOME, ask_app, running_app


def is_it_there() -> bool:
    answer, _ = ask_app("GET", "/books", {"Host": "localhost"})
    return answer.status == 200


def main() -> None:
    with tempfile.TemporaryDirectory() as folder, running_app(Path(folder), AT_HOME):
        print("the library is online:", is_it_there())


if __name__ == "__main__":
    main()
