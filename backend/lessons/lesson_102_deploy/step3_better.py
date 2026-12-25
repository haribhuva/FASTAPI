"""Settings for the internet, a front door, and a check from outside."""

import tempfile
from pathlib import Path

from deploy.check_server import check, show
from lessons.lesson_102_deploy.library import (
    AT_HOME,
    CAREFUL,
    front_door,
    running_app,
)


def look_at_server(folder: Path, settings: dict[str, str]) -> dict[str, str | None]:
    with running_app(folder, settings), front_door(folder) as server:
        return check(server)


def main() -> None:
    with tempfile.TemporaryDirectory() as folder:
        print("with a front door, but still with the settings from home:")
        show(look_at_server(Path(folder), AT_HOME))
        print("\nwith a front door and the settings for the internet:")
        show(look_at_server(Path(folder), CAREFUL))


if __name__ == "__main__":
    main()
