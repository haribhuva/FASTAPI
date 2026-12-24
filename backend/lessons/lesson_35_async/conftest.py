"""Run the async tests of this folder with asyncio, as in lesson 24."""

import pytest


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"
