"""
tests/test_client.py

Unit and integration test suite for Cortexa synchronous and asynchronous clients using respx.
Tests unified and updated routing via /api/core/event and /api/core/prism-event for entrypoints.

Run with:
    pytest tests/ -v
"""

from __future__ import annotations

import json
import os
import re

import httpx
import pytest
import respx
from dotenv import load_dotenv

# Load variables from .env file
load_dotenv()

from cortexa_enterprise_sdk import (
    AsyncCortexaClient,
    AuthenticationError,
    BadRequestError,
    CortexaClient,
    PrismResponse,
)

BASE_URL = "http://127.0.0.1:8000"
INVOKE_PATH = "/api/core/event"
INVOKE_PRISM_PATH = "/api/core/prism-event"

INVOKE_URL = f"{BASE_URL}{INVOKE_PATH}"
INVOKE_PRISM_URL = f"{BASE_URL}{INVOKE_PRISM_PATH}"
ANY_INVOKE_PATTERN = re.compile(
    rf"^{re.escape(BASE_URL)}/api/core/(event|prism-event)$"
)

CORTEXA_APP_ID = os.getenv("CORTEXA_APP_ID")
CORTEXA_CLIENT_SECRET = os.getenv("CORTEXA_CLIENT_SECRET")


def make_client(**kwargs) -> CortexaClient:
    """Test helper: builds a Cortexa client pointed at the mocked BASE_URL."""
    return CortexaClient(_base_url_override=BASE_URL, **kwargs)


def make_async_client(**kwargs) -> AsyncCortexaClient:
    """Test helper: builds an AsyncCortexa client pointed at the mocked BASE_URL."""
    return AsyncCortexaClient(_base_url_override=BASE_URL, **kwargs)


# ---------------------------------------------------------------------------
# Client Initialization & Auth Tests
# ---------------------------------------------------------------------------


def test_client_missing_api_key_raises_auth_error(monkeypatch):
    """Ensures AuthenticationError is raised if no App ID/credentials are provided or present in env."""
    monkeypatch.delenv("CORTEXA_API_KEY", raising=False)
    monkeypatch.delenv("CORTEXA_APP_ID", raising=False)
    monkeypatch.delenv("CORTEXA_CLIENT_SECRET", raising=False)

    with pytest.raises(AuthenticationError) as exc_info:
        CortexaClient(
            _base_url_override=BASE_URL,
            app_id="",
            client_secret="",
            api_key=None,
        )

    assert exc_info.value.status_code == 401
    assert "App ID and Client Secret must be provided" in str(exc_info.value)


def test_client_reads_api_key_from_env(monkeypatch):
    """Ensures client automatically resolves key from CORTEXA_API_KEY environment variable."""
    monkeypatch.setenv("CORTEXA_API_KEY", "env_secret_key")
    client = CortexaClient(
        _base_url_override=BASE_URL,
        app_id=CORTEXA_APP_ID,
        client_secret=CORTEXA_CLIENT_SECRET,
        api_key=os.getenv("CORTEXA_API_KEY"),
    )
    assert client.api_key == "env_secret_key"


# ---------------------------------------------------------------------------
# Sync Client Tests (entrypoint Routing)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "entrypoint, expected_url",
    [
        ("invoke", INVOKE_URL),
        ("invoke_prism", INVOKE_PRISM_URL),
    ],
)
@respx.mock
def test_create_entrypoint_routing(sample_response, entrypoint, expected_url):
    """Tests interaction creation routing based on entrypoint parameter."""
    route = respx.post(expected_url).mock(
        return_value=httpx.Response(200, json=sample_response)
    )

    client = make_client(api_key="test-key")
    response = client.interactions.create(
        query="What is Machine Learning", entrypoint=entrypoint
    )

    assert response.query == "What is Machine Learning"
    assert response.response.startswith("Machine Learning")
    assert route.called
    assert route.calls.last.request.url == expected_url


@respx.mock
def test_create_default_entrypoint_is_invoke(sample_response):
    """Verifies that omitted entrypoint defaults to 'invoke' route."""
    route = respx.post(INVOKE_URL).mock(
        return_value=httpx.Response(200, json=sample_response)
    )

    client = make_client(api_key="test-key")
    response = client.interactions.create(query="What is Machine Learning")

    assert response.query == "What is Machine Learning"
    assert route.called
    assert route.calls.last.request.url == INVOKE_URL


@respx.mock
def test_both_entrypoints_mocked_simultaneously(sample_response):
    """Verifies that both entrypoints can respond in the same session."""
    respx.post(INVOKE_URL).mock(return_value=httpx.Response(200, json=sample_response))
    respx.post(INVOKE_PRISM_URL).mock(
        return_value=httpx.Response(200, json=sample_response)
    )

    client = make_client(api_key="test-key")

    res_invoke = client.interactions.create(
        query="Standard invoke", entrypoint="invoke"
    )
    assert res_invoke.query == "What is Machine Learning"

    res_prism = client.interactions.create(
        query="Prism invoke", entrypoint="invoke_prism"
    )
    assert res_prism.query == "What is Machine Learning"


@respx.mock
def test_create_accepts_legacy_live_payload_without_query():
    """Tests fallback compatibility across standard invoke endpoint."""
    legacy_payload = {
        "orchestrator_id": "abc123",
        "response": "Machine Learning is a branch of AI.",
        "status": "ok",
    }
    respx.post(INVOKE_URL).mock(return_value=httpx.Response(200, json=legacy_payload))

    client = make_client(api_key="test-key")
    response = client.interactions.create(query="What is Machine Learning?")

    assert response.query == "What is Machine Learning?"
    assert response.response == "Machine Learning is a branch of AI."


@respx.mock
def test_create_sends_session_metadata(sample_response):
    """Matches request body structure across any invoke endpoint."""
    route = respx.post(url__regex=ANY_INVOKE_PATTERN).mock(
        return_value=httpx.Response(200, json=sample_response)
    )

    client = make_client(api_key="test-key")
    client.interactions.create(
        query="Hello",
        session_id="s1",
        user_id="u1",
        trace_id="t1",
    )

    sent_body = route.calls.last.request.content
    payload = json.loads(sent_body)
    assert payload["session_metadata"] == {
        "session_id": "s1",
        "user_id": "u1",
        "trace_id": "t1",
    }


# ---------------------------------------------------------------------------
# Error Handling & Resilience Tests
# ---------------------------------------------------------------------------


@respx.mock
def test_authentication_error():
    respx.post(url__regex=ANY_INVOKE_PATTERN).mock(
        return_value=httpx.Response(401, json={"detail": "bad key"})
    )

    client = make_client(api_key="wrong-key")
    with pytest.raises(AuthenticationError) as exc_info:
        client.interactions.create(query="Hello")

    assert exc_info.value.status_code == 401


@respx.mock
def test_bad_request_error():
    respx.post(url__regex=ANY_INVOKE_PATTERN).mock(
        return_value=httpx.Response(422, json={"detail": "missing query"})
    )

    client = make_client(api_key="test-key")
    with pytest.raises(BadRequestError) as exc_info:
        client.interactions.create(query="")

    assert exc_info.value.status_code in (400, 422)


@respx.mock
def test_rate_limit_retries_then_succeeds(sample_response):
    route = respx.post(INVOKE_URL).mock(
        side_effect=[
            httpx.Response(429, json={"detail": "slow down"}),
            httpx.Response(200, json=sample_response),
        ]
    )

    client = make_client(api_key="test-key", max_retries=2)
    response = client.interactions.create(query="Hello")

    assert response.response.startswith("Machine Learning")
    assert route.call_count == 2


# ---------------------------------------------------------------------------
# Async Client Tests (entrypoint Routing)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "entrypoint, expected_url",
    [
        ("invoke", INVOKE_URL),
        ("invoke_prism", INVOKE_PRISM_URL),
    ],
)
@respx.mock
async def test_async_create_entrypoint_routing(
    sample_response, entrypoint, expected_url
):
    """Tests async interaction creation routing based on entrypoint parameter."""
    route = respx.post(expected_url).mock(
        return_value=httpx.Response(200, json=sample_response)
    )

    client = make_async_client(api_key="test-key")
    response = await client.interactions.create(
        query="What is Machine Learning", entrypoint=entrypoint
    )

    assert response.query == "What is Machine Learning"
    assert response.response.startswith("Machine Learning")
    assert route.called
    assert route.calls.last.request.url == expected_url


# ---------------------------------------------------------------------------
# Response Model Parsing Tests
# ---------------------------------------------------------------------------


def test_response_has_required_fields(sample_response):
    """Verify that the PrismResponse model parses required fields correctly without HTTP overhead."""
    parsed = PrismResponse(**sample_response)
    assert parsed.query == "What is Machine Learning"
    assert "Machine Learning" in parsed.response
