"""
tests/conftest.py

Shared pytest fixtures across the test suite for the Cortexa Enterprise SDK.
Automatically falls back to localhost if the QA environment is offline.
"""

from __future__ import annotations

import copy
import os
from typing import Any

import httpx
import pytest
from dotenv import load_dotenv

from cortexa_enterprise_sdk import AsyncCortexaClient, CortexaClient

# Load variables from .env file
load_dotenv()

DEFAULT_APP_ID = os.getenv("CORTEXA_APP_ID", "61d2fe2d-d471-4573-81ac-26df3eca2d8a")
DEFAULT_CLIENT_SECRET = os.getenv(
    "CORTEXA_CLIENT_SECRET", "386486bd-19e7-41c5-b699-f502dfbb5fb4"
)

PRIMARY_QA_URL: str = "https://qa.cortexaenterprise.ai"
LOCAL_URL: str = "http://127.0.0.1:8000"


def _resolve_test_base_url() -> str:
    """Check QA environment first; fall back to local if offline."""
    env_override = os.getenv("CORTEXA_CORE_BASE_URL")
    if env_override:
        return env_override

    try:
        response = httpx.post(f"{PRIMARY_QA_URL}/api/core/ping", json={}, timeout=2.0)
        if response.status_code < 500:
            return PRIMARY_QA_URL
    except Exception:  # noqa: BLE001
        print(
            f"\n[Cortexa SDK Tests] Primary environment ({PRIMARY_QA_URL}) is offline. "
            f"Falling back to local development server ({LOCAL_URL})."
        )

    return LOCAL_URL


TEST_BASE_URL: str = _resolve_test_base_url()

# Both standard invoke and invoke_prism route to the prism endpoint due to backend limitations
TEST_INVOKE_URL: str = f"{TEST_BASE_URL}/api/core/invoke-prism"
TEST_INVOKE_PRISM_URL: str = f"{TEST_BASE_URL}/api/core/invoke-prism"

SAMPLE_RESPONSE: dict[str, Any] = {
    "query": "What is Machine Learning",
    "response": (
        "Machine Learning (ML) is a branch of artificial intelligence that"
        " enables systems to learn and improve from experience without being"
        " explicitly programmed."
    ),
    "ai_metadata": None,
    "decision_gate": None,
    "intent_classifier": None,
    "workload_classifier": None,
    "collector": None,
    "challenger": None,
    "planner": None,
    "communicator": None,
    "composer": None,
}


@pytest.fixture
def sample_response() -> dict[str, Any]:
    """Returns a fresh copy of the sample response JSON."""
    return copy.deepcopy(SAMPLE_RESPONSE)


@pytest.fixture
def sync_client() -> CortexaClient:
    """Returns a pre-configured synchronous Cortexa client for unit tests."""
    return CortexaClient(
        api_key="test_cortexa_key_12345",
        app_id=DEFAULT_APP_ID,
        client_secret=DEFAULT_CLIENT_SECRET,
        _base_url_override=TEST_BASE_URL,
    )


@pytest.fixture
def async_client() -> AsyncCortexaClient:
    """Returns a pre-configured asynchronous Cortexa client for unit tests."""
    return AsyncCortexaClient(
        api_key="test_cortexa_key_12345",
        app_id=DEFAULT_APP_ID,
        client_secret=DEFAULT_CLIENT_SECRET,
        _base_url_override=TEST_BASE_URL,
    )
