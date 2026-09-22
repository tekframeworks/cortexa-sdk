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
from dotenv import load_dotenv

from cortexa_enterprise_sdk import AsyncCortexaClient, CortexaClient
from cortexa_enterprise_sdk.resources.response import EntrypointType

# Load variables from .env file
load_dotenv()

LIVE_TEST_REASON: str = "Set CORTEXA_RUN_LIVE_TESTS=1 to run the live integration test."
BASE_URL: str = os.getenv("CORTEXA_CORE_BASE_URL", "") or os.getenv(
    "CORTEXA_CORE_URL", "https://qa.cortexaenterprise.ai"
)
API_KEY: str = os.getenv("CORTEXA_API_KEY", "test-key")
APP_ID: str = os.getenv("CORTEXA_APP_ID", "61d2fe2d-d471-4573-81ac-26df3eca2d8a")
CLIENT_SECRET: str = os.getenv(
    "CORTEXA_CLIENT_SECRET", "386486bd-19e7-41c5-b699-f502dfbb5fb4"
)

QUERY_TEXT: str = "What is ML?"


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
    with CortexaClient(
        api_key=API_KEY,
        app_id=APP_ID,
        client_secret=CLIENT_SECRET,
        _base_url_override=BASE_URL,
    ) as client:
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
        api_key=API_KEY,
        app_id=APP_ID,
        client_secret=CLIENT_SECRET,
        _base_url_override=BASE_URL,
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
