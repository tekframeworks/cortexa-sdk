"""Unit tests for synchronous and asynchronous heartbeat resources."""

from unittest.mock import AsyncMock, patch

import pytest

from cortexa_enterprise_sdk import (
    APIConnectionError,
    AsyncCortexaEnterpriseClient,
    CortexaEnterpriseClient,
)
from cortexa_enterprise_sdk.types.heartbeat import HeartbeatResponse


class TestHeartbeatSync:
    def test_heartbeat_resource_exists(
        self, sync_client: CortexaEnterpriseClient
    ) -> None:
        assert sync_client.heartbeat is not None

    def test_sync_heartbeat_success(self, sync_client: CortexaEnterpriseClient) -> None:
        expected = HeartbeatResponse(status="ok", message="healthy")

        with patch.object(
            sync_client.heartbeat,
            "heartbeat",
            return_value=expected,
        ):
            response = sync_client.heartbeat.heartbeat()

        assert isinstance(response, HeartbeatResponse)
        assert response.status == "ok"

    def test_sync_heartbeat_offline(self, sync_client: CortexaEnterpriseClient) -> None:
        with (
            patch.object(
                sync_client.heartbeat,
                "heartbeat",
                side_effect=APIConnectionError("Server unreachable"),
            ),
            pytest.raises(APIConnectionError, match="Server unreachable"),
        ):
            sync_client.heartbeat.heartbeat()


class TestHeartbeatAsync:
    @pytest.mark.asyncio
    async def test_async_heartbeat_resource_exists(
        self, async_client: AsyncCortexaEnterpriseClient
    ) -> None:
        assert async_client.heartbeat is not None
        await async_client.close()

    @pytest.mark.asyncio
    async def test_async_heartbeat_success(
        self, async_client: AsyncCortexaEnterpriseClient
    ) -> None:
        expected = HeartbeatResponse(status="ok", message="healthy")

        with patch.object(
            async_client.heartbeat,
            "heartbeat",
            new_callable=AsyncMock,
            return_value=expected,
        ):
            response = await async_client.heartbeat.heartbeat()

        assert isinstance(response, HeartbeatResponse)
        assert response.status == "ok"
        await async_client.close()

    @pytest.mark.asyncio
    async def test_async_heartbeat_offline(
        self, async_client: AsyncCortexaEnterpriseClient
    ) -> None:
        with (
            patch.object(
                async_client.heartbeat,
                "heartbeat",
                new_callable=AsyncMock,
                side_effect=APIConnectionError("Server unreachable"),
            ),
            pytest.raises(APIConnectionError, match="Server unreachable"),
        ):
            await async_client.heartbeat.heartbeat()

        await async_client.close()
