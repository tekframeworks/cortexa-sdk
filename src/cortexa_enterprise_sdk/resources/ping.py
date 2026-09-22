"""
resources/ping.py

Manages lightweight health-check interactions with Cortexa Core and local environments.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import httpx

from ..types.ping import PingResponse

if TYPE_CHECKING:
    from .._base_client import AsyncBaseClient, BaseClient

# Endpoint path for health check
PING_PATH = "/api/core/ping"
LOCAL_DEFAULT_URL = "http://127.0.0.1:8000"


class PingResource:
    """Synchronous resource for health checks across core and local environments."""

    def __init__(self, client: BaseClient) -> None:
        self._client = client

    def ping(self, check_local: bool = False) -> PingResponse | dict[str, Any]:
        """
        Verify connection and authentication status with Cortexa Core.
        If check_local is True, also verifies connection against http://127.0.0.1:8000.
        """
        # Primary core ping using client configuration
        primary_data = self._client.post(PING_PATH, json={})
        primary_response = PingResponse.model_validate(primary_data)

        if not check_local:
            return primary_response

        # Optional local check
        local_result = {"core": primary_response.model_dump(), "local": None}
        try:
            local_url = f"{LOCAL_DEFAULT_URL}{PING_PATH}"
            with httpx.Client(timeout=3.0) as temp_client:
                resp = temp_client.post(local_url, json={})
                if resp.status_code == 200:
                    local_result["local"] = resp.json()
                else:
                    local_result["local"] = {
                        "status": "error",
                        "code": resp.status_code,
                    }
        except Exception as e:  # noqa: BLE001
            local_result["local"] = {"status": "unreachable", "error": str(e)}

        return local_result


class AsyncPingResource:
    """Asynchronous resource for health checks across core and local environments."""

    def __init__(self, client: AsyncBaseClient) -> None:
        self._client = client

    async def ping(self, check_local: bool = False) -> PingResponse | dict[str, Any]:
        """
        Verify connection and authentication status with Cortexa Core asynchronously.
        If check_local is True, also verifies connection against http://127.0.0.1:8000.
        """
        primary_data = await self._client.post(PING_PATH, json={})
        primary_response = PingResponse.model_validate(primary_data)

        if not check_local:
            return primary_response

        local_result = {"core": primary_response.model_dump(), "local": None}
        try:
            local_url = f"{LOCAL_DEFAULT_URL}{PING_PATH}"
            async with httpx.AsyncClient(timeout=3.0) as temp_client:
                resp = await temp_client.post(local_url, json={})
                if resp.status_code == 200:
                    local_result["local"] = resp.json()
                else:
                    local_result["local"] = {
                        "status": "error",
                        "code": resp.status_code,
                    }
        except Exception as e:  # noqa: BLE001
            local_result["local"] = {"status": "unreachable", "error": str(e)}

        return local_result
