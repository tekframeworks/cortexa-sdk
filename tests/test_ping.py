"""
test_ping.py

Tests for the ping resource (lightweight health check feature).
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
        """Verify that ping() returns a PingResponse object."""
        with CortexaClient(api_key="test-key") as client:
            # This will fail if the core is not running, which is expected
            # in unit tests. Use a mock or integration test environment.
            try:
                response = client.ping.ping()
                assert isinstance(response, PingResponse)
                assert response.status in ("connected", "ok", "pong")
            except (
                APIConnectionError,
                AuthenticationError,
                NotFoundError,
            ):
                # Expected if core is not running or auth is not configured.
                pytest.skip("Cortexa Core not available for integration test")

    def test_ping_resource_exists(self):
        """Verify that client has a ping resource."""
        with CortexaClient(api_key="test-key") as client:
            assert hasattr(client, "ping")
            assert client.ping is not None


class TestPingAsync:
    """Tests for asynchronous ping."""

    @pytest.mark.asyncio
    async def test_async_ping_returns_ping_response(self):
        """Verify that async ping() returns a PingResponse object."""
        async with AsyncCortexaClient(api_key="test-key") as client:
            # This will fail if the core is not running, which is expected
            # in unit tests. Use a mock or integration test environment.
            try:
                response = await client.ping.ping()
                assert isinstance(response, PingResponse)
                assert response.status in ("connected", "ok", "pong")
            except (
                APIConnectionError,
                AuthenticationError,
                NotFoundError,
            ):
                # Expected if core is not running or auth is not configured.
                pytest.skip("Cortexa Core not available for integration test")

    @pytest.mark.asyncio
    async def test_async_ping_resource_exists(self):
        """Verify that async client has a ping resource."""
        async with AsyncCortexaClient(api_key="test-key") as client:
            assert hasattr(client, "ping")
            assert client.ping is not None
