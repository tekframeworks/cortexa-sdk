"""
resources/heartbeat.py

Manages lightweight heartbeat and health-check interactions with Cortexa Core and local environments.
"""

import httpx

from .._base_client import AsyncBaseClient, BaseClient
from ..types.heartbeat import HeartbeatResponse

HEARTBEAT_PATH = "/api/core/graphs/{graph_name}/ping"
DEFAULT_BASE_URL = "https://app.cortexaenterprise.ai"


def _check_external_ping(base_url: str, endpoint: str) -> dict[str, object]:
    try:
        with httpx.Client(timeout=3.0) as client:
            resp = client.post(f"{base_url.rstrip('/')}{endpoint}", json={})
            return (
                resp.json()
                if resp.status_code == 200
                else {"status": "error", "code": resp.status_code}
            )
    except (httpx.RequestError, OSError) as e:
        return {"status": "unreachable", "error": str(e)}


async def _check_external_ping_async(base_url: str, endpoint: str) -> dict[str, object]:
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            resp = await client.post(f"{base_url.rstrip('/')}{endpoint}", json={})
            return (
                resp.json()
                if resp.status_code == 200
                else {"status": "error", "code": resp.status_code}
            )
    except (httpx.RequestError, OSError) as e:
        return {"status": "unreachable", "error": str(e)}


class HeartbeatResource:
    """Synchronous resource for health checks across core and local environments."""

    def __init__(self, client: BaseClient) -> None:
        self._client = client

    def heartbeat(
        self,
        check_local: bool = False,
        graph_name: str = "default",
        base_url: str = DEFAULT_BASE_URL,
    ) -> HeartbeatResponse | dict[str, object]:
        """Verify connection and authentication status with Cortexa Core via heartbeat."""
        endpoint = HEARTBEAT_PATH.format(graph_name=graph_name)
        primary_response = HeartbeatResponse.model_validate(
            self._client.post(endpoint, json={})
        )

        if not check_local:
            return primary_response

        return {
            "core": primary_response.model_dump(),
            "local": _check_external_ping(base_url, endpoint),
        }


class AsyncHeartbeatResource:
    """Asynchronous resource for health checks across core and local environments."""

    def __init__(self, client: AsyncBaseClient) -> None:
        self._client = client

    async def heartbeat(
        self,
        check_local: bool = False,
        graph_name: str = "default",
        base_url: str = DEFAULT_BASE_URL,
    ) -> HeartbeatResponse | dict[str, object]:
        """Verify connection and authentication status with Cortexa Core asynchronously via heartbeat."""
        endpoint = HEARTBEAT_PATH.format(graph_name=graph_name)
        primary_response = HeartbeatResponse.model_validate(
            await self._client.post(endpoint, json={})
        )

        if not check_local:
            return primary_response

        return {
            "core": primary_response.model_dump(),
            "local": await _check_external_ping_async(base_url, endpoint),
        }
