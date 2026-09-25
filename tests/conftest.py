"""
tests/conftest.py

Shared pytest fixtures across the test suite for the Cortexa Enterprise SDK.
Automatically falls back to localhost if the core environment is offline.
"""

from __future__ import annotations

import copy
import os

import httpx
import pytest
from dotenv import load_dotenv

from cortexa_enterprise_sdk import AsyncCortexaClient, CortexaClient

# Load variables from .env file
load_dotenv()

CORTEXA_APP_ID = os.getenv("CORTEXA_APP_ID")
CORTEXA_CLIENT_SECRET = os.getenv("CORTEXA_CLIENT_SECRET")

DEFAULT_Dev_URL = "https://dev.cortexaenterprise.ai"
CORTEXA_CORE_BASE_URL: str = os.getenv("CORTEXA_CORE_BASE_URL", DEFAULT_Dev_URL)
LOCAL_URL: str = os.getenv("CORTEXA_LOCAL_URL", "http://127.0.0.1:8000")
PRIMARY_QA_URL: str = "https://qa.cortexaenterprise.ai"
LOCAL_URL: str = "http://127.0.0.1:8000"


def _resolve_test_base_url() -> str:
    """Check core environment first; fall back to local if offline."""
    env_override = os.getenv("CORTEXA_CORE_BASE_URL", DEFAULT_Dev_URL)

    try:
        # Heartbeat uses GET method
        response = httpx.get(f"{env_override}/api/core/heartbeat", timeout=2.0)
        if response.status_code < 500:
            return env_override
    except (httpx.RequestError, OSError):
        print(
            f"\n[Cortexa SDK Tests] Primary environment ({env_override}) is offline. "
            f"Falling back to local development server ({LOCAL_URL})."
        )

    return LOCAL_URL


TEST_BASE_URL: str = _resolve_test_base_url()

# Endpoint URLs
TEST_EVENT_URL: str = f"{TEST_BASE_URL}/api/core/event"
TEST_PRISM_EVENT_URL: str = f"{TEST_BASE_URL}/api/core/prism-event"
TEST_HEARTBEAT_URL: str = f"{TEST_BASE_URL}/api/core/heartbeat"
# Both standard event and prism_event route to the prism endpoint due to backend limitations
TEST_EVENT_URL: str = f"{TEST_BASE_URL}/api/core/prism-event"
TEST_PRISM_EVENT_URL: str = f"{TEST_BASE_URL}/api/core/prism-event"

SAMPLE_RESPONSE: dict[str, object] = {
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
def sample_response() -> dict[str, object]:
    """Returns a fresh copy of the sample response JSON."""
    return copy.deepcopy(SAMPLE_RESPONSE)


@pytest.fixture
def sync_client() -> CortexaClient:
    """Returns a pre-configured synchronous Cortexa client for unit tests."""
    return CortexaClient(
        api_key="test_cortexa_key_12345",
        app_id=CORTEXA_APP_ID,
        client_secret=CORTEXA_CLIENT_SECRET,
        _base_url_override=TEST_BASE_URL,
    )


@pytest.fixture
def async_client() -> AsyncCortexaClient:
    """Returns a pre-configured asynchronous Cortexa client for unit tests."""
    return AsyncCortexaClient(
        api_key="test_cortexa_key_12345",
        app_id=CORTEXA_APP_ID,
        client_secret=CORTEXA_CLIENT_SECRET,
        _base_url_override=TEST_BASE_URL,
    )
