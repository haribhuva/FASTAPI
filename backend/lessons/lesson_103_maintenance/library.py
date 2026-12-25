"""Our real scripts, with a pretend docker, and a library that we may destroy."""

import os
import shutil
import subprocess
from pathlib import Path

from sqlalchemy import Engine, text

from lessons.lesson_100_load_test.library import practice_library

BACKEND = Path(__file__).parents[2]
SIZES = {"books": 2_000, "members": 50, "reviews": 3_000}
TOOLS = ("pg_dump", "pg_restore", "createdb", "dropdb", "psql")

# "docker compose exec -T database pg_dump ..." starts pg_dump in the box of the
# database. Here it starts the pg_dump of this computer. All else is real.
PRETEND_DOCKER = """#!/usr/bin/env bash
shift 4
exec "$@"
"""

__all__ = ["SIZES", "Helper", "count", "practice_library", "tools_are_missing"]


def tools_are_missing() -> str:
    """The programs of PostgreSQL that this lesson needs, but does not find."""
    return ", ".join(tool for tool in TOOLS if shutil.which(tool) is None)


class Helper:
    """Runs a script for the practice library, with a folder for the backups."""

    def __init__(self, engine: Engine, folder: Path) -> None:
        self.folder = folder
        self.backups = folder / "backups"
        self.backups.mkdir(exist_ok=True)
        docker = folder / "docker"
        docker.write_text(PRETEND_DOCKER)
        docker.chmod(0o755)
        url = engine.url
        self.database = str(url.database)
        self.copy = f"{self.database}_copy"
        self.environment = os.environ | {
            "PATH": f"{folder}:{os.environ['PATH']}",
            "PGHOST": str(url.host),
            "PGPORT": str(url.port),
            "PGPASSWORD": str(url.password),
            "DATABASE": self.database,
            "FOLDER": str(self.backups),
        }

    def run(self, *command: str, **more: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            command,
            cwd=BACKEND,
            env=self.environment | more,
            capture_output=True,
            text=True,
            check=False,
        )

    def back_up(self, **more: str) -> subprocess.CompletedProcess[str]:
        return self.run("bash", "deploy/backup.sh", **more)

    def restore(self, file: Path, **more: str) -> subprocess.CompletedProcess[str]:
        return self.run("bash", "deploy/restore.sh", str(file), self.copy, **more)

    def ask(self, question: str, database: str | None = None) -> str:
        options = ("--username", "library", "--dbname", database or self.database)
        done = self.run("psql", *options, "-X", "-A", "-t", "--command", question)
        return (done.stdout or done.stderr).strip()

    def newest(self) -> Path:
        return max(self.backups.glob("*.dump"))


def count(engine: Engine, table: str) -> int:
    with engine.connect() as connection:
        return connection.scalar(text(f"SELECT count(*) FROM {table}")) or 0
