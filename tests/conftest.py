"""
tests/conftest.py

Purpose:
    Shared pytest fixtures used across all test files. The main thing
    defined here is `SAMPLE_RESPONSE` -- a realistic fixture of the exact
    JSON that /api/core/invoke returns from Cortexa Core.

    The SDK exposes only the simple response (query + answer). The core
    handles all internal pipeline complexity.
"""

import pytest

SAMPLE_RESPONSE = {
    "query": "What is Machine Learning",
    "response": "Machine Learning (ML) is a branch of artificial intelligence that enables systems to learn and improve from experience without being explicitly programmed.",
}


@pytest.fixture
def sample_response() -> dict:
    """Returns a fresh copy of the sample /invoke response JSON."""
    import copy

    return copy.deepcopy(SAMPLE_RESPONSE)
