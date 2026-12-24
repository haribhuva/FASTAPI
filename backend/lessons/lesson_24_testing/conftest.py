"""pytest reads this file by itself. Its fixtures work in the whole folder."""

import pytest


@pytest.fixture
def anyio_backend() -> str:
    """Run async tests with asyncio, the event loop that we use."""
    return "asyncio"
