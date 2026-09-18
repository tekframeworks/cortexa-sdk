"""
tests/test_live_debug.py

Integration smoke tests for live Cortexa Core endpoints (/prism-event).
These tests hit a real running server instance when CORTEXA_RUN_LIVE_TESTS=1.

Run with:
    CORTEXA_RUN_LIVE_TESTS=1 CORTEXA_CORE_BASE_URL=https://qa.cortexaenterprise.ai pytest tests/test_live_debug.py -v -s
"""

from __future__ import annotations

import json
import os
import sys
from typing import Any

import httpx
import pytest
from dotenv import load_dotenv

from cortexa_enterprise_sdk import CortexaClient
from cortexa_enterprise_sdk.resources.response import EntrypointType

# Load variables from .env file
load_dotenv()

LIVE_TEST_REASON: str = (
    "Set CORTEXA_RUN_LIVE_TESTS=1 to run the live integration smoke tests."
)
BASE_URL: str = os.getenv("CORTEXA_CORE_BASE_URL", "") or os.getenv(
    "CORTEXA_CORE_URL", "http://127.0.0.1:8000"
)
API_KEY: str = os.getenv("CORTEXA_API_KEY", "test-key")
APP_ID: str = os.getenv("CORTEXA_APP_ID", "61d2fe2d-d471-4573-81ac-26df3eca2d8a")
CLIENT_SECRET: str = os.getenv(
    "CORTEXA_CLIENT_SECRET", "386486bd-19e7-41c5-b699-f502dfbb5fb4"
)

TEST_PAYLOAD: dict[str, str] = {
    "query": (
        "According to the ICH Q1B photostability document in our knowledge"
        " base, why must dark controls (protected samples) be placed alongside"
        " the authentic sample during light exposure?"
    )
}


@pytest.mark.skipif(
    os.getenv("CORTEXA_RUN_LIVE_TESTS") != "1",
    reason=LIVE_TEST_REASON,
)
@pytest.mark.parametrize(
    "endpoint_path",
    ["/api/core/prism-event"],
)
def test_live_raw_invoke_endpoints(endpoint_path: str) -> None:
    """Smoke test raw HTTP POST against live invoke endpoints using httpx."""
    url = f"{BASE_URL}{endpoint_path}"

    resp = httpx.post(
        url,
        json=TEST_PAYLOAD,
        headers={"Authorization": f"Bearer {API_KEY}"},
        timeout=120.0,
    )

    assert resp.status_code == 200, (
        f"Unexpected status code {resp.status_code} from {url}:\n{resp.text}"
    )

    body: dict[str, Any] = resp.json()
    assert isinstance(body, dict), f"Expected dict response, got {type(body)}"
    assert "response" in body, f"Key 'response' missing in output body: {body}"
    assert body.get("status") in {"completed", "ok", "success", "done", None} or (
        "status" not in body
    )

    sys.stdout.write(f"\n--- Live Response from {endpoint_path} ---\n")
    sys.stdout.write(json.dumps(body, indent=2))
    sys.stdout.write("\n")
    sys.stdout.flush()


@pytest.mark.skipif(
    os.getenv("CORTEXA_RUN_LIVE_TESTS") != "1",
    reason=LIVE_TEST_REASON,
)
@pytest.mark.parametrize("entrypoint", ["invoke", "invoke_prism"])
def test_live_sdk_client_invoke(entrypoint: EntrypointType) -> None:
    """Smoke test live invocation using the high-level CortexaClient SDK class across entrypoints."""
    client = CortexaClient(
        api_key=API_KEY,
        app_id=APP_ID,
        client_secret=CLIENT_SECRET,
        _base_url_override=BASE_URL,
    )

    response = client.interactions.create(
        query=TEST_PAYLOAD["query"], entrypoint=entrypoint
    )

    assert response.query == TEST_PAYLOAD["query"]
    assert response.response is not None and len(response.response) > 0

    sys.stdout.write(f"\n--- Live SDK Client Response ({entrypoint}) ---\n")
    sys.stdout.write(f"Query: {response.query}\n")
    sys.stdout.write(f"Response: {response.response}\n")
    sys.stdout.flush()
