import json
import re

import httpx
import pytest
import respx

from cortexa_enterprise_sdk import (
    AsyncCortexaEnterpriseClient,
    AuthenticationError,
    BadRequestError,
    CortexaEnterpriseClient,
    PrismResponse,
)

TEST_BASE_URL = "https://app.cortexaenterprise.ai"
EVENT_URL = f"{TEST_BASE_URL}/api/core/graphs/prod/event"
PRISM_EVENT_URL = f"{TEST_BASE_URL}/api/core/graphs/prod/prism-event"
TEST_BASE_URL = "https://app.cortexaenterprise.ai"
EVENT_URL = f"{TEST_BASE_URL}/api/core/graphs/prod/event"
PRISM_EVENT_URL = f"{TEST_BASE_URL}/api/core/graphs/prod/prism-event"

ANY_INVOKE_PATTERN = re.compile(
    rf"^{re.escape(TEST_BASE_URL)}/api/core/graphs/[^/]+/(event|prism-event)$"
)

CORTEXA_APP_ID = "app_id_test_placeholder"
CORTEXA_CLIENT_SECRET = "client_secret_test_placeholder"
CORTEXA_LLM_CONFIG_ID = "llm_config_test_placeholder"
CORTEXA_APP_ID = "app_id_test_placeholder"
CORTEXA_CLIENT_SECRET = "client_secret_test_placeholder"
CORTEXA_LLM_CONFIG_ID = "llm_config_test_placeholder"


def make_client(**kwargs) -> CortexaEnterpriseClient:
    return CortexaEnterpriseClient(
        app_id=CORTEXA_APP_ID,
        client_secret=CORTEXA_CLIENT_SECRET,
        llm_config_id=CORTEXA_LLM_CONFIG_ID,
        base_url=TEST_BASE_URL,
        llm_config_id=CORTEXA_LLM_CONFIG_ID,
        base_url=TEST_BASE_URL,
        **kwargs,
    )


def make_async_client(**kwargs) -> AsyncCortexaEnterpriseClient:
    return AsyncCortexaEnterpriseClient(
        app_id=CORTEXA_APP_ID,
        client_secret=CORTEXA_CLIENT_SECRET,
        llm_config_id=CORTEXA_LLM_CONFIG_ID,
        base_url=TEST_BASE_URL,
        llm_config_id=CORTEXA_LLM_CONFIG_ID,
        base_url=TEST_BASE_URL,
        **kwargs,
    )


def test_client_missing_credentials_raises_error():
    with pytest.raises(ValueError, match="App ID, Client Secret"):
def test_client_missing_credentials_raises_error():
    with pytest.raises(ValueError, match="App ID, Client Secret"):
        CortexaEnterpriseClient(
            app_id="",
            client_secret="",
            llm_config_id=CORTEXA_LLM_CONFIG_ID,
            base_url=TEST_BASE_URL,
            llm_config_id=CORTEXA_LLM_CONFIG_ID,
            base_url=TEST_BASE_URL,
        )


@pytest.mark.parametrize(
    "entrypoint, expected_url",
    [
        ("event", EVENT_URL),
        ("prism-event", PRISM_EVENT_URL),
    ],
)
@respx.mock
def test_create_entrypoint_routing(sample_response, entrypoint, expected_url):
    route = respx.post(expected_url).mock(
        return_value=httpx.Response(200, json=sample_response)
    )

    with make_client() as client:
        response = client.interactions.create(
            query="What is Machine Learning",
            entrypoint=entrypoint,
        )
    with make_client() as client:
        response = client.interactions.create(
            query="What is Machine Learning",
            entrypoint=entrypoint,
        )

    assert response.query == "What is Machine Learning"
    assert response.response.startswith("Machine Learning")
    assert route.called
    assert str(route.calls.last.request.url) == expected_url
    assert str(route.calls.last.request.url) == expected_url


@respx.mock
def test_create_default_entrypoint_is_event(sample_response):
    route = respx.post(EVENT_URL).mock(
        return_value=httpx.Response(200, json=sample_response)
    )

    with make_client() as client:
        response = client.interactions.create(query="What is Machine Learning")
    with make_client() as client:
        response = client.interactions.create(query="What is Machine Learning")

    assert response.query == "What is Machine Learning"
    assert route.called
    assert str(route.calls.last.request.url) == EVENT_URL
    assert str(route.calls.last.request.url) == EVENT_URL


@respx.mock
def test_both_entrypoints_mocked_simultaneously(sample_response):
    respx.post(EVENT_URL).mock(return_value=httpx.Response(200, json=sample_response))
    respx.post(PRISM_EVENT_URL).mock(
        return_value=httpx.Response(200, json=sample_response)
    )

    with make_client() as client:
        event_response = client.interactions.create(
            query="Standard event",
            entrypoint="event",
        )
        prism_response = client.interactions.create(
            query="Prism event",
            entrypoint="prism-event",
        )

    assert event_response.query == "What is Machine Learning"
    assert prism_response.query == "What is Machine Learning"
    with make_client() as client:
        event_response = client.interactions.create(
            query="Standard event",
            entrypoint="event",
        )
        prism_response = client.interactions.create(
            query="Prism event",
            entrypoint="prism-event",
        )

    assert event_response.query == "What is Machine Learning"
    assert prism_response.query == "What is Machine Learning"


@respx.mock
def test_create_sends_session_metadata(sample_response):
    route = respx.post(url__regex=ANY_INVOKE_PATTERN).mock(
        return_value=httpx.Response(200, json=sample_response)
    )

    with make_client() as client:
        client.interactions.create(
            query="Hello",
            session_id="s1",
            user_id="u1",
            trace_id="t1",
        )
    with make_client() as client:
        client.interactions.create(
            query="Hello",
            session_id="s1",
            user_id="u1",
            trace_id="t1",
        )

    payload = json.loads(route.calls.last.request.content)

    payload = json.loads(route.calls.last.request.content)

    assert payload["session_metadata"] == {
        "session_id": "s1",
        "user_id": "u1",
        "trace_id": "t1",
    }
    assert payload["context"] == []


@respx.mock
def test_create_sends_context(sample_response):
    route = respx.post(url__regex=ANY_INVOKE_PATTERN).mock(
        return_value=httpx.Response(200, json=sample_response)
    )
    context = [{"content": "chunk", "metadata": {"source": "doc.pdf"}}]

    with make_client() as client:
        client.interactions.create(query="Hello", context=context)

    payload = json.loads(route.calls.last.request.content)
    assert payload["context"] == context


@respx.mock
def test_authentication_error():
    respx.post(url__regex=ANY_INVOKE_PATTERN).mock(
        return_value=httpx.Response(401, json={"detail": "bad credentials"})
    )

    with make_client() as client, pytest.raises(AuthenticationError) as exc_info:
    with make_client() as client, pytest.raises(AuthenticationError) as exc_info:
        client.interactions.create(query="Hello")

    assert exc_info.value.status_code == 401


@respx.mock
def test_bad_request_error():
    respx.post(url__regex=ANY_INVOKE_PATTERN).mock(
        return_value=httpx.Response(422, json={"detail": "missing query"})
    )

    with make_client() as client, pytest.raises(BadRequestError) as exc_info:
    with make_client() as client, pytest.raises(BadRequestError) as exc_info:
        client.interactions.create(query="")

    assert exc_info.value.status_code == 422
    assert exc_info.value.status_code == 422


@respx.mock
def test_rate_limit_retries_then_succeeds(sample_response):
    route = respx.post(EVENT_URL).mock(
        side_effect=[
            httpx.Response(429, json={"detail": "slow down"}),
            httpx.Response(200, json=sample_response),
        ]
    )

    with make_client(max_retries=2) as client:
        response = client.interactions.create(query="Hello")
    with make_client(max_retries=2) as client:
        response = client.interactions.create(query="Hello")

    assert response.response.startswith("Machine Learning")
    assert route.call_count == 2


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
    sample_response,
    entrypoint,
    expected_url,
    sample_response,
    entrypoint,
    expected_url,
):
    route = respx.post(expected_url).mock(
        return_value=httpx.Response(200, json=sample_response)
    )

    async with make_async_client() as client:
        response = await client.interactions.create(
            query="What is Machine Learning",
            entrypoint=entrypoint,
        )
    async with make_async_client() as client:
        response = await client.interactions.create(
            query="What is Machine Learning",
            entrypoint=entrypoint,
        )

    assert response.query == "What is Machine Learning"
    assert response.response.startswith("Machine Learning")
    assert route.called
    assert str(route.calls.last.request.url) == expected_url
    assert str(route.calls.last.request.url) == expected_url


def test_response_has_required_fields(sample_response):
    parsed = PrismResponse(**sample_response)


    assert parsed.query == "What is Machine Learning"
    assert "Machine Learning" in parsed.response
