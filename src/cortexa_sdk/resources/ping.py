"""
resources/ping.py

Manages lightweight health-check interactions with Cortexa Core.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ..types.ping import PingResponse

if TYPE_CHECKING:
    from .._base_client import AsyncBaseClient, BaseClient

# Endpoint path for health check
PING_PATH = "/api/core/ping"


class PingResource:
    """Synchronous resource for health checks."""

    def __init__(self, client: BaseClient) -> None:
        self._client = client

    def ping(self) -> PingResponse:
        """Verify connection and authentication status with Cortexa Core."""
        data = self._client.post(PING_PATH, json={})
        return PingResponse.model_validate(data)


class AsyncPingResource:
    """Asynchronous resource for health checks."""

    def __init__(self, client: AsyncBaseClient) -> None:
        self._client = client

    async def ping(self) -> PingResponse:
        """Verify connection and authentication status with Cortexa Core asynchronously."""
        data = await self._client.post(PING_PATH, json={})
        return PingResponse.model_validate(data)
