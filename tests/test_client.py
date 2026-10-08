"""
tests/test_client.py

Unit and integration test suite for Cortexa synchronous and asynchronous clients using respx.
Tests graph-namespaced routing via /api/core/graphs/{graph_name}/event and prism-event.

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

from cortexa_enterprise_sdk import (
    AsyncCortexaClient,
    AsyncCortexaEnterpriseClient,
    AuthenticationError,
    BadRequestError,
    CortexaClient,
    CortexaEnterpriseClient,
    PrismResponse,
)

# Load variables from .env file
load_dotenv()

TEST_BASE_URL = "http://127.0.0.1:8000"
EVENT_PATH = "/api/core/graphs/prod/event"
PRISM_EVENT_PATH = "/api/core/graphs/prod/prism-event"

EVENT_URL = f"{TEST_BASE_URL}{EVENT_PATH}"
PRISM_EVENT_URL = f"{TEST_BASE_URL}{PRISM_EVENT_PATH}"
ANY_INVOKE_PATTERN = re.compile(
    rf"^{re.escape(TEST_BASE_URL)}/api/core/graphs/[^/]+/(event|prism-event)$"
)

CORTEXA_APP_ID = os.getenv("CORTEXA_APP_ID")
CORTEXA_CLIENT_SECRET = os.getenv("CORTEXA_CLIENT_SECRET")


def make_client(**kwargs) -> CortexaEnterpriseClient:
    """Test helper: builds a Cortexa enterprise client pointed at the mocked TEST_BASE_URL."""
    return CortexaEnterpriseClient(
        app_id=CORTEXA_APP_ID,
        client_secret=CORTEXA_CLIENT_SECRET,
        _base_url_override=TEST_BASE_URL,
        **kwargs,
    )


def make_async_client(**kwargs) -> AsyncCortexaEnterpriseClient:
    """Test helper: builds an AsyncCortexa enterprise client pointed at the mocked TEST_BASE_URL."""
    return AsyncCortexaEnterpriseClient(
        app_id=CORTEXA_APP_ID,
        client_secret=CORTEXA_CLIENT_SECRET,
        _base_url_override=TEST_BASE_URL,
        **kwargs,
    )


# ---------------------------------------------------------------------------
# Client Initialization & Auth Tests
# ---------------------------------------------------------------------------


def test_legacy_aliases():
    """Verify legacy aliases remain backward-compatible with enterprise clients."""
    assert CortexaClient is CortexaEnterpriseClient
    assert AsyncCortexaClient is AsyncCortexaEnterpriseClient


def test_client_missing_credentials_raises_auth_error(monkeypatch):
    """Ensures AuthenticationError is raised if credentials are missing or empty."""
    monkeypatch.delenv("CORTEXA_APP_ID", raising=False)
    monkeypatch.delenv("CORTEXA_CLIENT_SECRET", raising=False)

    with pytest.raises(AuthenticationError) as exc_info:
        CortexaEnterpriseClient(
            app_id="",
            client_secret="",
            _base_url_override=TEST_BASE_URL,
        )

    assert exc_info.value.status_code == 401
    assert "App ID and Client Secret must be provided" in str(exc_info.value)


# ---------------------------------------------------------------------------
# Sync Client Tests (Entrypoint Routing)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "entrypoint, expected_url",
    [
        ("event", EVENT_URL),
        ("prism-event", PRISM_EVENT_URL),
    ],
)
@respx.mock
def test_create_entrypoint_routing(sample_response, entrypoint, expected_url):
    """Tests interaction creation routing based on entrypoint parameter."""
    route = respx.post(expected_url).mock(
        return_value=httpx.Response(200, json=sample_response)
    )

    client = make_client()
    response = client.interactions.create(
        query="What is Machine Learning", entrypoint=entrypoint
    )

    assert response.query == "What is Machine Learning"
    assert response.response.startswith("Machine Learning")
    assert route.called
    assert route.calls.last.request.url == expected_url


@respx.mock
def test_create_default_entrypoint_is_event(sample_response):
    """Verifies that omitted entrypoint defaults to 'event' route."""
    route = respx.post(EVENT_URL).mock(
        return_value=httpx.Response(200, json=sample_response)
    )

    client = make_client()
    response = client.interactions.create(query="What is Machine Learning")

    assert response.query == "What is Machine Learning"
    assert route.called
    assert route.calls.last.request.url == EVENT_URL


@respx.mock
def test_both_entrypoints_mocked_simultaneously(sample_response):
    """Verifies that both entrypoints can respond in the same session."""
    respx.post(EVENT_URL).mock(return_value=httpx.Response(200, json=sample_response))
    respx.post(PRISM_EVENT_URL).mock(
        return_value=httpx.Response(200, json=sample_response)
    )

    client = make_client()

    res_invoke = client.interactions.create(query="Standard event", entrypoint="event")
    assert res_invoke.query == "What is Machine Learning"

    res_prism = client.interactions.create(
        query="Prism event", entrypoint="prism-event"
    )
    assert res_prism.query == "What is Machine Learning"


@respx.mock
def test_create_sends_session_metadata(sample_response):
    """Matches request body structure across any event endpoint."""
    route = respx.post(url__regex=ANY_INVOKE_PATTERN).mock(
        return_value=httpx.Response(200, json=sample_response)
    )

    client = make_client()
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
        return_value=httpx.Response(401, json={"detail": "bad credentials"})
    )

    client = make_client()
    with pytest.raises(AuthenticationError) as exc_info:
        client.interactions.create(query="Hello")

    assert exc_info.value.status_code == 401


@respx.mock
def test_bad_request_error():
    respx.post(url__regex=ANY_INVOKE_PATTERN).mock(
        return_value=httpx.Response(422, json={"detail": "missing query"})
    )

    client = make_client()
    with pytest.raises(BadRequestError) as exc_info:
        client.interactions.create(query="")

    assert exc_info.value.status_code in (400, 422)


@respx.mock
def test_rate_limit_retries_then_succeeds(sample_response):
    route = respx.post(EVENT_URL).mock(
        side_effect=[
            httpx.Response(429, json={"detail": "slow down"}),
            httpx.Response(200, json=sample_response),
        ]
    )

    client = make_client(max_retries=2)
    response = client.interactions.create(query="Hello")

    assert response.response.startswith("Machine Learning")
    assert route.call_count == 2


# ---------------------------------------------------------------------------
# Async Client Tests (Entrypoint Routing)
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "entrypoint, expected_url",
    [
        ("event", EVENT_URL),
        ("prism-event", PRISM_EVENT_URL),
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

    client = make_async_client()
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
