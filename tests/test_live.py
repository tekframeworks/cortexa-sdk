"""
tests/test_live.py

Integration smoke tests for synchronous and asynchronous live document lookups.
Tests both standard (/api/core/event) and Prism (/api/core/prism-event) endpoints via `entrypoint`.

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
    "CORTEXA_CORE_URL", "https://dev.cortexaenterprise.ai"
)
CORTEXA_APP_ID: str = os.getenv("CORTEXA_APP_ID", "")
CORTEXA_CLIENT_SECRET: str = os.getenv("CORTEXA_CLIENT_SECRET", "")

QUERY_TEXT: str = "What is ML?"


@pytest.mark.skipif(
    os.getenv("CORTEXA_RUN_LIVE_TESTS") != "1",
    reason=LIVE_TEST_REASON,
)
@pytest.mark.parametrize(
    "entrypoint, expected_endpoint",
    [
        ("event", "/api/core/event"),
        ("prism-event", "/api/core/prism-event"),
    ],
)
def test_live_sync_document_lookup(
    entrypoint: EntrypointType, expected_endpoint: str
) -> None:
    """Smoke test synchronous document lookup targeting /api/core/event (entrypoint='event') and /api/core/prism-event (entrypoint='prism-event')."""
    with CortexaClient(
        app_id=CORTEXA_APP_ID,
        client_secret=CORTEXA_CLIENT_SECRET,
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
        ("event", "/api/core/event"),
        ("prism-event", "/api/core/prism-event"),
    ],
)
async def test_live_async_document_lookup(
    entrypoint: EntrypointType, expected_endpoint: str
) -> None:
    """Smoke test asynchronous document lookup targeting /api/core/event (entrypoint='event') and /api/core/prism-event (entrypoint='prism-event')."""
    async with AsyncCortexaClient(
        app_id=CORTEXA_APP_ID,
        client_secret=CORTEXA_CLIENT_SECRET,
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
