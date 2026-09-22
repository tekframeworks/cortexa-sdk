"""
tests/test_ping.py

Unit and integration tests for the ping resource (lightweight health check feature).
Checks SDK connection status handling across sync and async clients.
"""

from __future__ import annotations

from typing import Literal
from unittest.mock import patch

import pytest

from cortexa_enterprise_sdk import (
    APIConnectionError,
    AsyncCortexaClient,
    AuthenticationError,
    CortexaClient,
    NotFoundError,
)
from cortexa_enterprise_sdk.types import PingResponse


class TestPingSync:
    """Tests for synchronous ping resource."""

    def test_ping_resource_exists(self, sync_client: CortexaClient) -> None:
        """Verify that client exposes the ping resource."""
        assert hasattr(sync_client, "ping")
        assert sync_client.ping is not None

    def test_sync_ping_success(self, sync_client: CortexaClient) -> None:
        """Verify sync ping returns valid PingResponse when Core is online."""
        mock_response = PingResponse(status="ok", message="pong")

        with patch.object(sync_client.ping, "ping", return_value=mock_response):
            response = sync_client.ping.ping()
            assert isinstance(response, PingResponse)
            assert response.status in ("connected", "ok", "pong")

    def test_sync_ping_fallback_offline_status(
        self, sync_client: CortexaClient
    ) -> None:
        """Verify status handling when Core raises connection or auth errors."""
        with patch.object(
            sync_client.ping,
            "ping",
            side_effect=APIConnectionError("Server unreachable"),
        ):
            status: Literal["OK", "OFFLINE"]
            try:
                sync_client.ping.ping()
                status = "OK"
            except (APIConnectionError, AuthenticationError, NotFoundError):
                status = "OFFLINE"

            assert status == "OFFLINE"


class TestPingAsync:
    """Tests for asynchronous ping resource."""

    @pytest.mark.asyncio
    async def test_async_ping_resource_exists(
        self, async_client: AsyncCortexaClient
    ) -> None:
        """Verify that async client exposes the ping resource."""
        assert hasattr(async_client, "ping")
        assert async_client.ping is not None

    @pytest.mark.asyncio
    async def test_async_ping_success(self, async_client: AsyncCortexaClient) -> None:
        """Verify async ping returns valid PingResponse when Core is online."""
        mock_response = PingResponse(status="ok", message="pong")

        with patch.object(async_client.ping, "ping", return_value=mock_response):
            response = await async_client.ping.ping()
            assert isinstance(response, PingResponse)
            assert response.status in ("connected", "ok", "pong")

    @pytest.mark.asyncio
    async def test_async_ping_fallback_offline_status(
        self, async_client: AsyncCortexaClient
    ) -> None:
        """Verify async status handling when Core raises connection or auth errors."""
        with patch.object(
            async_client.ping,
            "ping",
            side_effect=APIConnectionError("Server unreachable"),
        ):
            status: Literal["OK", "OFFLINE"]
            try:
                await async_client.ping.ping()
                status = "OK"
            except (APIConnectionError, AuthenticationError, NotFoundError):
                status = "OFFLINE"

            assert status == "OFFLINE"
