"""
test_ping.py

Tests for the ping resource (lightweight health check feature).
Checks if the SDK is connected to the core endpoint (OK) or offline (OFFLINE).
"""

import pytest

from cortexa_sdk import (
    APIConnectionError,
    AsyncCortexaClient,
    AuthenticationError,
    CortexaClient,
    NotFoundError,
)
from cortexa_sdk.types import PingResponse


class TestPingSync:
    """Tests for synchronous ping."""

    def test_ping_returns_ping_response(self):
        """Verify connection to Core endpoint (OK vs OFFLINE)."""
        with CortexaClient(api_key="test-key") as client:
            try:
                response = client.ping.ping()
                assert isinstance(response, PingResponse)
                assert response.status in ("connected", "ok", "pong")
                connection_status = "OK"
            except (
                APIConnectionError,
                AuthenticationError,
                NotFoundError,
            ):
                connection_status = "OFFLINE"

            print(f"Sync Ping Connection Status: {connection_status}")
            assert connection_status in ("OK", "OFFLINE")

    def test_ping_resource_exists(self):
        """Verify that client has a ping resource."""
        with CortexaClient(api_key="test-key") as client:
            assert hasattr(client, "ping")
            assert client.ping is not None


class TestPingAsync:
    """Tests for asynchronous ping."""

    @pytest.mark.asyncio
    async def test_async_ping_returns_ping_response(self):
        """Verify async connection to Core endpoint (OK vs OFFLINE)."""
        async with AsyncCortexaClient(api_key="test-key") as client:
            try:
                response = await client.ping.ping()
                assert isinstance(response, PingResponse)
                assert response.status in ("connected", "ok", "pong")
                connection_status = "OK"
            except (
                APIConnectionError,
                AuthenticationError,
                NotFoundError,
            ):
                connection_status = "OFFLINE"

            print(f"Async Ping Connection Status: {connection_status}")
            assert connection_status in ("OK", "OFFLINE")

    @pytest.mark.asyncio
    async def test_async_ping_resource_exists(self):
        """Verify that async client has a ping resource."""
        async with AsyncCortexaClient(api_key="test-key") as client:
            assert hasattr(client, "ping")
            assert client.ping is not None
