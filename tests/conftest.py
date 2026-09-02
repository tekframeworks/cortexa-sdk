"""
tests/conftest.py

Shared pytest fixtures across the test suite for the Cortexa SDK.
"""

from __future__ import annotations

import copy
from typing import Any

import pytest

from cortexa_sdk import AsyncCortexaClient, CortexaClient

TEST_API_KEY: str = "test_cortexa_key_12345"
TEST_BASE_URL: str = "http://127.0.0.1:8000"

TEST_INVOKE_URL: str = f"{TEST_BASE_URL}/api/core/invoke"
TEST_INVOKE_PRISM_URL: str = f"{TEST_BASE_URL}/api/core/invoke-prism"

SAMPLE_RESPONSE: dict[str, Any] = {
    "query": "What is Machine Learning",
    "response": (
        "Machine Learning (ML) is a branch of artificial intelligence that"
        " enables systems to learn and improve from experience without being"
        " explicitly programmed."
    ),
}


@pytest.fixture
def sample_response() -> dict[str, Any]:
    """Returns a fresh copy of the sample response JSON."""
    return copy.deepcopy(SAMPLE_RESPONSE)


@pytest.fixture
def sync_client() -> CortexaClient:
    """Returns a pre-configured synchronous Cortexa client for unit tests."""
    return CortexaClient(api_key=TEST_API_KEY, _base_url_override=TEST_BASE_URL)


@pytest.fixture
def async_client() -> AsyncCortexaClient:
    """Returns a pre-configured asynchronous Cortexa client for unit tests."""
    return AsyncCortexaClient(api_key=TEST_API_KEY, _base_url_override=TEST_BASE_URL)
