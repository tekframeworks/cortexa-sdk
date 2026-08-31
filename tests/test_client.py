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
        interaction = client.interactions.create(query="What is Machine Learning")

    assert interaction.content.startswith("Machine Learning")
    assert interaction.answer == interaction.content
    assert interaction.usage.total_tokens == 984
    assert interaction.matched_intents == ["Explain"]
    assert interaction.was_allowed is True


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
        interaction = client.interactions.create(query="Hello")

    assert interaction.content.startswith("Machine Learning")
    assert route.call_count == 2


# ---------------------------------------------------------------------------
# Async client tests
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
@respx.mock
async def test_async_create_success(sample_response):
    respx.post(PRISM_URL).mock(return_value=httpx.Response(200, json=sample_response))

    async with make_async_client(api_key="test-key") as client:
        interaction = await client.interactions.create(query="What is Machine Learning")

    assert interaction.content.startswith("Machine Learning")
    assert interaction.usage.total_tokens == 984


# ---------------------------------------------------------------------------
# Response model tests (no HTTP involved)
# ---------------------------------------------------------------------------


def test_trace_returns_ordered_log_lines(sample_response):
    from cortexa_sdk import PrismResponse

    parsed = PrismResponse(**sample_response)
    lines = parsed.trace()

    assert any(line.startswith("[DecisionGate]") for line in lines)
    assert any(line.startswith("[Composer]") for line in lines)
    # Optional nodes weren't in the fixture, so they should be skipped silently
    assert not any(line.startswith("[Planner]") for line in lines)
