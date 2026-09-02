"""
tests/test_live.py

Integration smoke tests for synchronous and asynchronous live document lookups.
Tests both standard (/api/core/invoke) and Prism (/api/core/invoke-prism) endpoints via `entrypoint`.

Runs against a live Cortexa Core instance when `CORTEXA_RUN_LIVE_TESTS=1`.

Run with:
    CORTEXA_RUN_LIVE_TESTS=1 pytest tests/test_live.py -v -s
"""

from __future__ import annotations

import os
import sys

import pytest

from cortexa_sdk import AsyncCortexaClient, CortexaClient
from cortexa_sdk.resources.response import EntrypointType

LIVE_TEST_REASON: str = "Set CORTEXA_RUN_LIVE_TESTS=1 to run the live integration test."
BASE_URL: str = os.getenv("CORTEXA_CORE_URL", "http://127.0.0.1:8000")
API_KEY: str = os.getenv("CORTEXA_API_KEY", "test-key")

QUERY_TEXT: str = (
    "According to the ICH Q1B photostability document in our knowledge base, "
    "why must dark controls (protected samples) be placed alongside the "
    "authentic sample during light exposure?"
)


@pytest.mark.skipif(
    os.getenv("CORTEXA_RUN_LIVE_TESTS") != "1",
    reason=LIVE_TEST_REASON,
)
@pytest.mark.parametrize(
    "entrypoint, expected_endpoint",
    [
        ("invoke", "/api/core/invoke"),
        ("invoke_prism", "/api/core/invoke-prism"),
    ],
)
def test_live_sync_document_lookup(
    entrypoint: EntrypointType, expected_endpoint: str
) -> None:
    """Smoke test synchronous document lookup targeting /invoke (entrypoint="invoke") and /invoke-prism (entrypoint="invoke_prism")."""
    with CortexaClient(api_key=API_KEY, _base_url_override=BASE_URL) as client:
        response = client.interactions.create(query=QUERY_TEXT, entrypoint=entrypoint)

    assert response.response is not None
    assert isinstance(response.query, str)
    assert isinstance(response.response, str)
    assert len(response.response.strip()) > 0

    sys.stdout.write(
        f"\n--- Sync Live Document Lookup [entrypoint={entrypoint} -> {expected_endpoint}] ---\n"
    )
    sys.stdout.write(response.response)
    sys.stdout.write("\n")
    sys.stdout.flush()


@pytest.mark.asyncio
@pytest.mark.skipif(
    os.getenv("CORTEXA_RUN_LIVE_TESTS") != "1",
    reason=LIVE_TEST_REASON,
)
@pytest.mark.parametrize(
    "entrypoint, expected_endpoint",
    [
        ("invoke", "/api/core/invoke"),
        ("invoke_prism", "/api/core/invoke-prism"),
    ],
)
async def test_live_async_document_lookup(
    entrypoint: EntrypointType, expected_endpoint: str
) -> None:
    """Smoke test asynchronous document lookup targeting /invoke (entrypoint="invoke") and /invoke-prism (entrypoint="invoke_prism")."""
    async with AsyncCortexaClient(
        api_key=API_KEY, _base_url_override=BASE_URL
    ) as client:
        response = await client.interactions.create(
            query=QUERY_TEXT, entrypoint=entrypoint
        )

    assert response.response is not None
    assert isinstance(response.query, str)
    assert isinstance(response.response, str)
    assert len(response.response.strip()) > 0

    sys.stdout.write(
        f"\n--- Async Live Document Lookup [entrypoint={entrypoint} -> {expected_endpoint}] ---\n"
    )
    sys.stdout.write(response.response)
    sys.stdout.write("\n")
    sys.stdout.flush()
