"""
_client.py

Public client entry points for Cortexa Enterprise SDK: CortexaEnterpriseClient and AsyncCortexaEnterpriseClient.
"""

from typing import cast

from ._base_client import (
    AsyncBaseClient,
    BaseClient,
)
from ._live import LiveManager
from .resources.heartbeat import AsyncHeartbeatResource, HeartbeatResource
from .resources.response import AsyncResponseResource, ResponseResource


class CortexaEnterpriseClient(BaseClient):
    """Synchronous client for Cortexa Core API using App ID and Client Secret."""

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.heartbeat = HeartbeatResource(self)
        self.interactions = ResponseResource(self)


class AsyncCortexaEnterpriseClient(AsyncBaseClient):
    """Asynchronous client for Cortexa Core API using App ID and Client Secret."""

    def __init__(self, *args, graph_name: str = "default", **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.heartbeat = AsyncHeartbeatResource(self)
        self.interactions = AsyncResponseResource(self)
        self.live = LiveManager(
            app_id=cast(str, self.app_id),
            client_secret=cast(str, self.client_secret),
            llm_config_id=self.llm_config_id,
            ws_url=f"{self.ws_base_url}/api/core/graphs/{graph_name}/ws",
        )


# Legacy aliases
CortexaClient = CortexaEnterpriseClient
AsyncCortexaClient = AsyncCortexaEnterpriseClient
AsyncCortexa = AsyncCortexaEnterpriseClient
