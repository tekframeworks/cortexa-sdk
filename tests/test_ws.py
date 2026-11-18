"""Tests for Cortexa Enterprise SDK REST and WebSocket interactions."""

from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest
import respx

from cortexa_enterprise_sdk import CortexaEnterpriseClient
from cortexa_enterprise_sdk._live import LiveContextManager
from cortexa_enterprise_sdk.types.live import LiveConnectConfig

QUERY_TEXT = (
    "According to the ICH Q1B photostability document in our knowledge base, "
    "why must dark controls (protected samples) be placed alongside the authentic "
    "sample during light exposure?"
)


@respx.mock
def test_rest_event(sync_client: CortexaEnterpriseClient, sample_response) -> None:
    respx.post("https://app.cortexaenterprise.ai/api/core/graphs/prod/event").mock(
        return_value=httpx.Response(200, json=sample_response)
    )
    response = sync_client.interactions.create(
        query=QUERY_TEXT,
        entrypoint="event",
        graph_name="prod",
    )

    assert response is not None
    assert response.query
    assert response.response


@pytest.mark.asyncio
async def test_websocket_connection() -> None:
    session = MagicMock()
    session.__aenter__ = AsyncMock(return_value=session)
    session.__aexit__ = AsyncMock(return_value=None)
    session.send = AsyncMock()

    with (
        patch.object(
            LiveContextManager,
            "__aenter__",
            new=AsyncMock(return_value=session),
        ),
        patch.object(
            LiveContextManager,
            "__aexit__",
            new=AsyncMock(return_value=None),
        ),
    ):
        async with LiveContextManager(
            ws_url="ws://test",
            app_id="app_id_test_placeholder",
            client_secret="client_secret_test_placeholder",
            llm_config_id="llm_config_test_placeholder",
            config=LiveConnectConfig(response_modalities=["TEXT"]),
        ) as live_session:
            await live_session.send(input=QUERY_TEXT, end_of_turn=True)

    session.send.assert_awaited_once_with(
        input=QUERY_TEXT,
        end_of_turn=True,
    )
