"""
tests/test_client.py

Purpose:
    Verifies the SDK behaves correctly WITHOUT needing a real running
    Cortexa Core server. `respx` intercepts httpx calls and returns
    canned responses, so these tests run fast and deterministically in CI.

    Note: the public `Cortexa`/`AsyncCortexa` classes deliberately do NOT
    accept a `base_url` argument (see _client.py). Tests use the private
    `_base_url_override` constructor argument (inherited from
    BaseClient/AsyncBaseClient) purely so they can point at a mocked URL
    instead of the real hardcoded CORTEXA_CORE_BASE_URL. SDK users should
    never use `_base_url_override` themselves.

Run with:
    pytest tests/ -v
"""

import httpx
import pytest
import respx

from cortexa_sdk import (
    AsyncCortexaClient,
    AuthenticationError,
    BadRequestError,
    CortexaClient,
)

BASE_URL = "http://127.0.0.1:8000"
PRISM_URL = f"{BASE_URL}/api/core/invoke"


def make_client(**kwargs) -> CortexaClient:
    """Test helper: builds a Cortexa client pointed at the mocked BASE_URL."""
    return CortexaClient(_base_url_override=BASE_URL, **kwargs)


def make_async_client(**kwargs) -> AsyncCortexaClient:
    """Test helper: builds an AsyncCortexa client pointed at the mocked BASE_URL."""
    return AsyncCortexaClient(_base_url_override=BASE_URL, **kwargs)


# ---------------------------------------------------------------------------
# Sync client tests
# ---------------------------------------------------------------------------


@respx.mock
def test_create_success(sample_response):
    respx.post(PRISM_URL).mock(return_value=httpx.Response(200, json=sample_response))

    with make_client(api_key="test-key") as client:
        response = client.interactions.create(query="What is Machine Learning")

    assert response.query == "What is Machine Learning"
    assert response.response.startswith("Machine Learning")
    assert isinstance(response.query, str)
    assert isinstance(response.response, str)


@respx.mock
def test_create_accepts_legacy_live_payload_without_query():
    legacy_payload = {
        "orchestrator_id": "abc123",
        "response": "Machine Learning is a branch of AI.",
        "status": "ok",
    }
    respx.post(PRISM_URL).mock(return_value=httpx.Response(200, json=legacy_payload))

    with make_client(api_key="test-key") as client:
        response = client.interactions.create(query="What is Machine Learning?")

    assert response.query == "What is Machine Learning?"
    assert response.response == "Machine Learning is a branch of AI."


@respx.mock
def test_create_sends_session_metadata(sample_response):
    route = respx.post(PRISM_URL).mock(
        return_value=httpx.Response(200, json=sample_response)
    )

    with make_client(api_key="test-key") as client:
        client.interactions.create(
            query="Hello",
            session_id="s1",
            user_id="u1",
            trace_id="t1",
        )

    import json

    sent_body = route.calls.last.request.content
    payload = json.loads(sent_body)
    assert payload["session_metadata"] == {
        "session_id": "s1",
        "user_id": "u1",
        "trace_id": "t1",
    }


@respx.mock
def test_authentication_error():
    respx.post(PRISM_URL).mock(
        return_value=httpx.Response(401, json={"detail": "bad key"})
    )

    with pytest.raises(AuthenticationError), make_client(api_key="wrong-key") as client:
        client.interactions.create(query="Hello")


@respx.mock
def test_bad_request_error():
    respx.post(PRISM_URL).mock(
        return_value=httpx.Response(422, json={"detail": "missing query"})
    )

    with pytest.raises(BadRequestError), make_client(api_key="test-key") as client:
        client.interactions.create(query="")


@respx.mock
def test_rate_limit_retries_then_succeeds(sample_response):
    route = respx.post(PRISM_URL).mock(
        side_effect=[
            httpx.Response(429, json={"detail": "slow down"}),
            httpx.Response(200, json=sample_response),
        ]
    )

    with make_client(api_key="test-key", max_retries=2) as client:
        response = client.interactions.create(query="Hello")

    assert response.response.startswith("Machine Learning")
    assert route.call_count == 2


# ---------------------------------------------------------------------------
# Async client tests
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
@respx.mock
async def test_async_create_success(sample_response):
    respx.post(PRISM_URL).mock(return_value=httpx.Response(200, json=sample_response))

    async with make_async_client(api_key="test-key") as client:
        response = await client.interactions.create(query="What is Machine Learning")

    assert response.query == "What is Machine Learning"
    assert response.response.startswith("Machine Learning")


# ---------------------------------------------------------------------------
# Response model tests (no HTTP involved)
# ---------------------------------------------------------------------------


def test_response_has_required_fields(sample_response):
    """Verify that the response has the required fields."""
    from cortexa_sdk import PrismResponse

    parsed = PrismResponse(**sample_response)
    assert parsed.query == "What is Machine Learning"
    assert "Machine Learning" in parsed.response
