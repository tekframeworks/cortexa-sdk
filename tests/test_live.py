"""Mock-based tests for synchronous and asynchronous document lookups."""

import httpx
import pytest
import respx

from cortexa_enterprise_sdk import (
    AsyncCortexaEnterpriseClient,
    CortexaEnterpriseClient,
)
from cortexa_enterprise_sdk.resources.response import EntrypointType

QUERY_TEXT = (
    "According to the ICH Q1B photostability document in our knowledge base, "
    "why must dark controls (protected samples) be placed alongside the "
    "authentic sample during light exposure?"
)

TEST_BASE_URL = "https://app.cortexaenterprise.ai"


@pytest.mark.parametrize(
    "entrypoint",
    ["event", "prism-event"],
)
@respx.mock
def test_mock_sync_document_lookup(
    sync_client: CortexaEnterpriseClient,
    sample_response: dict[str, object],
    entrypoint: EntrypointType,
) -> None:
    endpoint = f"{TEST_BASE_URL}/api/core/graphs/prod/{entrypoint}"

    route = respx.post(endpoint).mock(
        return_value=httpx.Response(200, json=sample_response)
    )

    response = sync_client.interactions.create(
        query=QUERY_TEXT,
        entrypoint=entrypoint,
        graph_name="prod",
    )

    assert response.response is not None
    assert isinstance(response.query, str)
    assert isinstance(response.response, str)
    assert response.response.strip()
    assert route.called
    assert str(route.calls.last.request.url) == endpoint


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "entrypoint",
    ["event", "prism-event"],
)
@respx.mock
async def test_mock_async_document_lookup(
    async_client: AsyncCortexaEnterpriseClient,
    sample_response: dict[str, object],
    entrypoint: EntrypointType,
) -> None:
    endpoint = f"{TEST_BASE_URL}/api/core/graphs/prod/{entrypoint}"

    route = respx.post(endpoint).mock(
        return_value=httpx.Response(200, json=sample_response)
    )

    try:
        response = await async_client.interactions.create(
            query=QUERY_TEXT,
            entrypoint=entrypoint,
            graph_name="prod",
        )

        assert response.response is not None
        assert isinstance(response.query, str)
        assert isinstance(response.response, str)
        assert response.response.strip()
        assert route.called
        assert str(route.calls.last.request.url) == endpoint
    finally:
        await async_client.close()
