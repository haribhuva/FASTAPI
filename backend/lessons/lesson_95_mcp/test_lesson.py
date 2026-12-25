"""These tests check the claims of lesson 95."""

import asyncio
from pathlib import Path

import pytest

from lessons.lesson_95_mcp import step1_works, step2_breaks
from lessons.lesson_95_mcp.measure import tokens_of_tools
from lessons.lesson_95_mcp.step3_better import try_wishes


def test_a_client_finds_and_uses_the_tools(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    asyncio.run(step1_works.main(step1_works.make_library(str(tmp_path))))
    shown = capsys.readouterr().out
    assert "find_books: Find books of the Smart Library" in shown
    assert "'title': 'Kim', 'copies': 1" in shown
    assert "There is no such book." in shown


def test_a_mighty_tool_shows_and_deletes_everything() -> None:
    members, _, count = asyncio.run(step2_breaks.main())
    assert "asha@example.com" in members[0]
    assert count == ["(0,)"]


def test_small_tools_refuse_bad_wishes(tmp_path: Path) -> None:
    refused = asyncio.run(try_wishes(step1_works.make_library(str(tmp_path))))
    assert refused[0] and refused[1] and refused[3]
    assert not refused[4]


def test_tools_cost_tokens() -> None:
    assert asyncio.run(tokens_of_tools()) > 20
