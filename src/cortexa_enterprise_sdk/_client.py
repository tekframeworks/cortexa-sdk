"""
_client.py

Public client entry points for Cortexa Enterprise SDK: CortexaEnterpriseClient and AsyncCortexaEnterpriseClient.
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


class CortexaEnterpriseClient(BaseClient):
    """
    Synchronous client for Cortexa Core API using App ID and Client Secret.

    Args:
        app_id: Optional App ID. Defaults to CORTEXA_APP_ID environment variable.
        client_secret: Optional Client Secret. Defaults to CORTEXA_CLIENT_SECRET environment variable.
        timeout: Per-request timeout in seconds. Defaults to 60.0s.
        max_retries: Maximum automatic retries on transient errors. Defaults to 2.
    """

    def __init__(
        self,
        app_id: str | None = None,
        client_secret: str | None = None,
        *,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        api_key: str | None = None,
        **_internal_kwargs: Any,
    ) -> None:
        if not api_key and "api_key" in _internal_kwargs:
            api_key = _internal_kwargs.pop("api_key")

        resolved_app_id = (
            app_id
            or os.getenv("CORTEXA_APP_ID")
            or api_key
            or os.getenv("CORTEXA_API_KEY")
        )
        resolved_client_secret = (
            client_secret
            or os.getenv("CORTEXA_CLIENT_SECRET")
            or api_key
            or os.getenv("CORTEXA_API_KEY")
        )

        if not resolved_app_id or not resolved_client_secret:
            raise AuthenticationError(
                "App ID and Client Secret must be provided or set in CORTEXA_APP_ID and CORTEXA_CLIENT_SECRET environment variables.",
                status_code=401,
            )

        self.api_key = api_key or resolved_app_id

        super().__init__(
            app_id=resolved_app_id,
            client_secret=resolved_client_secret,
            timeout=timeout,
            max_retries=max_retries,
            **_internal_kwargs,
        )

        self.ping = PingResource(self)
        self.interactions = ResponseResource(self)


class AsyncCortexaEnterpriseClient(AsyncBaseClient):
    """
    Asynchronous client for Cortexa Core API using App ID and Client Secret.

    Args:
        app_id: Optional App ID. Defaults to CORTEXA_APP_ID environment variable.
        client_secret: Optional Client Secret. Defaults to CORTEXA_CLIENT_SECRET environment variable.
        timeout: Per-request timeout in seconds. Defaults to 60.0s.
        max_retries: Maximum automatic retries on transient errors. Defaults to 2.
    """

    def __init__(
        self,
        app_id: str | None = None,
        client_secret: str | None = None,
        *,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        api_key: str | None = None,
        **_internal_kwargs: Any,
    ) -> None:
        if not api_key and "api_key" in _internal_kwargs:
            api_key = _internal_kwargs.pop("api_key")

        resolved_app_id = (
            app_id
            or os.getenv("CORTEXA_APP_ID")
            or api_key
            or os.getenv("CORTEXA_API_KEY")
        )
        resolved_client_secret = (
            client_secret
            or os.getenv("CORTEXA_CLIENT_SECRET")
            or api_key
            or os.getenv("CORTEXA_API_KEY")
        )

        if not resolved_app_id or not resolved_client_secret:
            raise AuthenticationError(
                "App ID and Client Secret must be provided or set in CORTEXA_APP_ID and CORTEXA_CLIENT_SECRET environment variables.",
                status_code=401,
            )

        self.api_key = api_key or resolved_app_id

        super().__init__(
            app_id=resolved_app_id,
            client_secret=resolved_client_secret,
            timeout=timeout,
            max_retries=max_retries,
            **_internal_kwargs,
        )

        self.ping = AsyncPingResource(self)
        self.interactions = AsyncResponseResource(self)

        # Utilize the ws_base_url property from AsyncBaseClient
        self._ws_url = f"{self.ws_base_url}/api/core/ws"

        # Ensure non-null assertions for mypy compatibility
        assert self.app_id is not None
        assert self.client_secret is not None

        self.live = LiveManager(
            app_id=self.app_id,
            client_secret=self.client_secret,
            ws_url=self._ws_url,
        )


# Legacy aliases
CortexaClient = CortexaEnterpriseClient
AsyncCortexaClient = AsyncCortexaEnterpriseClient
AsyncCortexa = AsyncCortexaEnterpriseClient
