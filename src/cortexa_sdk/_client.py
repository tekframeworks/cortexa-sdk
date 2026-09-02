"""
_client.py

Public client entry points for Cortexa Core API: CortexaClient and AsyncCortexaClient.
"""

from __future__ import annotations

import os
from typing import Any

from ._base_client import (
    DEFAULT_MAX_RETRIES,
    DEFAULT_TIMEOUT,
    AsyncBaseClient,
    BaseClient,
)
from ._exceptions import AuthenticationError
from ._live import LiveManager
from .resources.ping import AsyncPingResource, PingResource
from .resources.response import AsyncResponseResource, ResponseResource


class CortexaClient(BaseClient):
    """
    Synchronous client for Cortexa Core API.

    Args:
        api_key: Optional API key. Defaults to CORTEXA_API_KEY environment variable.
        timeout: Per-request timeout in seconds. Defaults to 60.0s.
        max_retries: Maximum automatic retries on transient errors. Defaults to 2.
    """

    def __init__(
        self,
        api_key: str | None = None,
        *,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        **_internal_kwargs: Any,
    ) -> None:
        resolved_api_key = api_key or os.getenv("CORTEXA_API_KEY")
        if not resolved_api_key:
            raise AuthenticationError(
                "API key must be provided or set in the CORTEXA_API_KEY environment variable.",
                status_code=401,
            )

        super().__init__(
            api_key=resolved_api_key,
            timeout=timeout,
            max_retries=max_retries,
            **_internal_kwargs,
        )

        self.ping = PingResource(self)
        self.interactions = ResponseResource(self)


class AsyncCortexaClient(AsyncBaseClient):
    """
    Asynchronous client for Cortexa Core API.

    Args:
        api_key: Optional API key. Defaults to CORTEXA_API_KEY environment variable.
        timeout: Per-request timeout in seconds. Defaults to 60.0s.
        max_retries: Maximum automatic retries on transient errors. Defaults to 2.
    """

    def __init__(
        self,
        api_key: str | None = None,
        *,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        **_internal_kwargs: Any,
    ) -> None:
        resolved_api_key = api_key or os.getenv("CORTEXA_API_KEY")
        if not resolved_api_key:
            raise AuthenticationError(
                "API key must be provided or set in the CORTEXA_API_KEY environment variable.",
                status_code=401,
            )

        super().__init__(
            api_key=resolved_api_key,
            timeout=timeout,
            max_retries=max_retries,
            **_internal_kwargs,
        )

        self.ping = AsyncPingResource(self)
        self.interactions = AsyncResponseResource(self)

        ws_base = self.base_url.replace("http://", "ws://").replace(
            "https://", "wss://"
        )
        self._ws_url = f"{ws_base.rstrip('/')}/api/core/ws"
        self.live = LiveManager(api_key=self.api_key, ws_url=self._ws_url)


# Legacy alias
AsyncCortexa = AsyncCortexaClient
