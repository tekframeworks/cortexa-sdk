"""Shared pytest fixtures for the Cortexa Enterprise SDK."""

import copy
from collections.abc import AsyncGenerator, Generator

import pytest
import pytest_asyncio
import respx
from respx import MockRouter

from cortexa_enterprise_sdk import AsyncCortexaEnterpriseClient, CortexaEnterpriseClient

CORTEXA_APP_ID = "app_id_test_placeholder"
CORTEXA_CLIENT_SECRET = "client_secret_test_placeholder"
CORTEXA_LLM_CONFIG_ID = "llm_config_test_placeholder"
TEST_BASE_URL = "https://app.cortexaenterprise.ai"

SAMPLE_RESPONSE: dict[str, object] = {
    "query": "What is Machine Learning",
    "response": (
        "Machine Learning (ML) is a branch of artificial intelligence "
        "that enables systems to learn and improve from experience "
        "without being explicitly programmed."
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


def pytest_configure(config: pytest.Config) -> None:
    """Register custom pytest markers."""
    config.addinivalue_line(
        "markers", "integration: mark test as integration test against a live server"
    )


@pytest.fixture(autouse=True)
def pass_through_local_integration() -> Generator[MockRouter, None, None]:
    """Allow real network requests to localhost integration server through respx."""
    with respx.mock(assert_all_called=False) as router:
        router.route(host="127.0.0.1").pass_through()
        yield router


@pytest.fixture
def mock_default_endpoints() -> Generator[MockRouter, None, None]:
    """Mock default API endpoints for offline testing."""
    with respx.mock(assert_all_called=False) as router:
        for endpoint in ("ping", "event", "prism-event"):
            router.post(f"{TEST_BASE_URL}/api/core/graphs/prod/{endpoint}").respond(
                status_code=200, json=SAMPLE_RESPONSE
            )

        yield router


@pytest.fixture
def sample_response() -> dict[str, object]:
    return copy.deepcopy(SAMPLE_RESPONSE)


@pytest.fixture
def sync_client() -> Generator[CortexaEnterpriseClient, None, None]:
    """Provide a synchronous SDK client."""
    with CortexaEnterpriseClient(
        app_id=CORTEXA_APP_ID,
        client_secret=CORTEXA_CLIENT_SECRET,
        llm_config_id=CORTEXA_LLM_CONFIG_ID,
        base_url=TEST_BASE_URL,
    ) as client:
        yield client


@pytest_asyncio.fixture
async def async_client() -> AsyncGenerator[AsyncCortexaEnterpriseClient, None]:
    """Provide an asynchronous SDK client."""
    client = AsyncCortexaEnterpriseClient(
        app_id=CORTEXA_APP_ID,
        client_secret=CORTEXA_CLIENT_SECRET,
        llm_config_id=CORTEXA_LLM_CONFIG_ID,
        base_url=TEST_BASE_URL,
    )
    try:
        yield client
    finally:
        await client.close()
