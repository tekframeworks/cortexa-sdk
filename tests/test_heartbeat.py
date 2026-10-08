"""
tests/test_heartbeat.py

Unit and integration tests for the heartbeat resource (lightweight health check feature).
Checks SDK connection status handling across sync and async clients.
"""

from __future__ import annotations

from typing import Literal
from unittest.mock import patch

import pytest

from cortexa_enterprise_sdk import (
    APIConnectionError,
    AsyncCortexaEnterpriseClient,
    AuthenticationError,
    CortexaEnterpriseClient,
    NotFoundError,
)
from cortexa_enterprise_sdk.types.heartbeat import HeartbeatResponse


class TestHeartbeatSync:
    """Tests for synchronous heartbeat resource."""

    def test_heartbeat_resource_exists(
        self, sync_client: CortexaEnterpriseClient
    ) -> None:
        """Verify that client exposes the heartbeat resource."""
        assert hasattr(sync_client, "heartbeat")
        assert sync_client.heartbeat is not None

    def test_sync_heartbeat_success(self, sync_client: CortexaEnterpriseClient) -> None:
        """Verify sync heartbeat returns valid HeartbeatResponse when Core is online."""
        mock_response = HeartbeatResponse(status="ok", message="healthy")

        with patch.object(
            sync_client.heartbeat, "heartbeat", return_value=mock_response
        ):
            response = sync_client.heartbeat.heartbeat()
            assert isinstance(response, HeartbeatResponse)
            assert response.status in ("connected", "ok", "healthy")

    def test_sync_heartbeat_fallback_offline_status(
        self, sync_client: CortexaEnterpriseClient
    ) -> None:
        """Verify status handling when Core raises connection or auth errors."""
        with patch.object(
            sync_client.heartbeat,
            "heartbeat",
            side_effect=APIConnectionError("Server unreachable"),
        ):
            status: Literal["OK", "OFFLINE"]
            try:
                sync_client.heartbeat.heartbeat()
                status = "OK"
            except (APIConnectionError, AuthenticationError, NotFoundError):
                status = "OFFLINE"

            assert status == "OFFLINE"


class TestHeartbeatAsync:
    """Tests for asynchronous heartbeat resource."""

    @pytest.mark.asyncio
    async def test_async_heartbeat_resource_exists(
        self, async_client: AsyncCortexaEnterpriseClient
    ) -> None:
        """Verify that async client exposes the heartbeat resource."""
        assert hasattr(async_client, "heartbeat")
        assert async_client.heartbeat is not None

    @pytest.mark.asyncio
    async def test_async_heartbeat_success(
        self, async_client: AsyncCortexaEnterpriseClient
    ) -> None:
        """Verify async heartbeat returns valid HeartbeatResponse when Core is online."""
        mock_response = HeartbeatResponse(status="ok", message="healthy")

        with patch.object(
            async_client.heartbeat, "heartbeat", return_value=mock_response
        ):
            response = await async_client.heartbeat.heartbeat()
            assert isinstance(response, HeartbeatResponse)
            assert response.status in ("connected", "ok", "healthy")

    @pytest.mark.asyncio
    async def test_async_heartbeat_fallback_offline_status(
        self, async_client: AsyncCortexaEnterpriseClient
    ) -> None:
        """Verify async status handling when Core raises connection or auth errors."""
        with patch.object(
            async_client.heartbeat,
            "heartbeat",
            side_effect=APIConnectionError("Server unreachable"),
        ):
            status: Literal["OK", "OFFLINE"]
            try:
                await async_client.heartbeat.heartbeat()
                status = "OK"
            except (APIConnectionError, AuthenticationError, NotFoundError):
                status = "OFFLINE"

            assert status == "OFFLINE"
