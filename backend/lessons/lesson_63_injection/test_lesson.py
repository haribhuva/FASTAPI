"""The attacker's tests. TRY=step1_works runs them against the weak version."""

import importlib
import os
import subprocess
import sys

import pytest
from fastapi.testclient import TestClient

from lessons.lesson_63_injection import step1_works
from lessons.lesson_63_injection.step2_breaks import steal_by_sorting, steal_directly

step = os.environ.get("TRY", "step3_better")
app = importlib.import_module(f"lessons.lesson_63_injection.{step}").app
client = TestClient(app, raise_server_exceptions=False)


def test_the_search_works() -> None:
    assert client.get("/books", params={"word": "u"}).json() == [
        "Dune",
        "Persuasion",
    ]
    small_first = client.get("/books", params={"sort": "pages"}).json()
    assert small_first == ["Persuasion", "Dune", "Emma"]


def test_nobody_reads_the_door_code_directly() -> None:
    assert steal_directly(client) == []


def test_nobody_reads_the_door_code_by_sorting() -> None:
    assert steal_by_sorting(client) == ""


@pytest.mark.parametrize("word", ["'", '"', "%", "_", "\\", "; DROP TABLE books"])
def test_strange_letters_are_only_letters(word: str) -> None:
    answer = client.get("/books", params={"word": word})
    assert (answer.status_code, answer.json()) == (200, [])


def test_the_attacks_really_work() -> None:
    weak = TestClient(step1_works.app)
    assert steal_directly(weak) == ["Libby has the code 4711"]
    assert steal_by_sorting(weak) == "4711"


def test_a_list_of_words_is_no_command_line() -> None:
    name = "dune.txt; echo stolen"
    show = [sys.executable, "-c", "import sys; print(sys.argv[1])", name]
    result = subprocess.run(show, capture_output=True, text=True, check=True)
    assert result.stdout.strip() == name
