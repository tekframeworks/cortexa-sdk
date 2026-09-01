"""
resources/ping.py

Purpose:
    Implements the ping resource for lightweight health checks.

    Provides methods to verify that the SDK can connect to Cortexa Core.
    This is useful for:
        - Application startup verification
        - Connection pool validation
        - Debugging connectivity issues

Used by:
    - _client.py -> CortexaClient.ping and AsyncCortexaClient.ping
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from ..types.ping import PingResponse

if TYPE_CHECKING:
    from .._base_client import AsyncBaseClient, BaseClient


class PingResource:
    """
    Synchronous ping resource for health checks.

    Allows an SDK user to verify connection to Cortexa Core:

        with CortexaClient(api_key="sk-...") as client:
            response = client.ping()
            print(response.status)  # "connected"
    """

    def __init__(self, client: BaseClient) -> None:
        self._client = client

    def ping(self) -> PingResponse:
        """
        Verify that the SDK can connect to Cortexa Core.

        Returns:
            PingResponse: Contains status and optional message.

        Raises:
            APIConnectionError: If the connection fails.
            AuthenticationError: If the API key is invalid.
            APIStatusError: On any other HTTP error.
        """
        data = self._client.post("/api/core/ping", json={})
        return PingResponse.model_validate(data)


class AsyncPingResource:
    """
    Asynchronous ping resource for health checks.

    Allows an SDK user to verify connection to Cortexa Core:

        async with AsyncCortexaClient(api_key="sk-...") as client:
            response = await client.ping()
            print(response.status)  # "connected"
    """

    def __init__(self, client: AsyncBaseClient) -> None:
        self._client = client

    async def ping(self) -> PingResponse:
        """
        Verify that the SDK can connect to Cortexa Core (async).

        Returns:
            PingResponse: Contains status and optional message.

        Raises:
            APIConnectionError: If the connection fails.
            AuthenticationError: If the API key is invalid.
            APIStatusError: On any other HTTP error.
        """
        data = await self._client.post("/api/core/ping", json={})
        return PingResponse.model_validate(data)
