"""DO NOT USE IN PRODUCTION. The same server, seen by a stranger."""

import tempfile
from pathlib import Path

from deploy.check_server import Server, check, show
from lessons.lesson_102_deploy.library import APP, AT_HOME, running_app


def look_at_careless_server(folder: Path) -> dict[str, str | None]:
    # No front door: visitors come straight to the app, and nothing is encrypted.
    server = Server("localhost", http_port=APP, https_port=APP, address="127.0.0.1")
    server.secret_doors = {APP: "the app without HTTPS"}
    with running_app(folder, AT_HOME):
        return check(server)


def main() -> None:
    with tempfile.TemporaryDirectory() as folder:
        show(look_at_careless_server(Path(folder)))


if __name__ == "__main__":
    main()
