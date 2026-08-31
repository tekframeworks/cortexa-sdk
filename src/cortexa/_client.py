"""
_client.py

Purpose:
    Defines the two classes an SDK user actually imports and uses:

        from cortexa_sdk import CortexaClient, AsyncCortexa

    These classes glue together:
        - The transport layer (_base_client.py) -> handles HTTP + auth + retries
        - The resource layer (resources/response.py) -> knows the endpoint shape

    DESIGN DECISION -- the Cortexa Core server address is fully hidden:
    ---------------------------------------------------------------
    The user only ever provides an `api_key`. There is NO `base_url`
    parameter on these public classes. The actual server address lives
    in exactly one place: `CORTEXA_CORE_BASE_URL` in `_base_client.py`.

    This means:
        - Users can never point the SDK at the wrong server by mistake
        - If Cortexa Core's URL ever changes, you update ONE constant and
          every installed copy of the SDK picks it up on next upgrade --
          no user code changes required
        - The public API stays as simple as:

              with CortexaClient(api_key="your_api_key") as client:
                  interaction = client.interactions.create(query="...")
                  print(interaction.content)

Usage:
    Synchronous:
        with CortexaClient(api_key="sk-...") as client:
            interaction = client.interactions.create(query="Hello!")

    Asynchronous:
        async with AsyncCortexa(api_key="sk-...") as client:
            interaction = await client.interactions.create(query="Hello!")
"""

from __future__ import annotations

from ._base_client import (
    DEFAULT_MAX_RETRIES,
    DEFAULT_TIMEOUT,
    AsyncBaseClient,
    BaseClient,
)
from ._live import LiveManager
from .resources.response import AsyncResponseResource, ResponseResource


class CortexaClient(BaseClient):
    """
    Synchronous client for the Cortexa Core API.

    Args:
        api_key: Your Cortexa API key, issued by the Cortexa Enterprise
            system. Sent as `Authorization: Bearer <api_key>` on every
            request. This is the ONLY thing you need to provide.
        timeout: Per-request timeout in seconds. Defaults to 60s.
        max_retries: Number of automatic retries on transient failures
            (connection errors, 429, 5xx). Defaults to 2.

    Attributes:
        interactions: `.interactions.create(...)` -- runs the full Cortexa Core
            reasoning pipeline (DecisionGate, Router, optional
            Planner/Collector/Challenger, Composer) and returns the
            final answer.

    Note:
        There is intentionally no `base_url` argument here. The Cortexa
        Core server address is managed internally by the SDK.
    """

    def __init__(
        self,
        api_key: str,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        **_internal_kwargs,
    ):
        # _internal_kwargs exists only so tests can pass `_base_url_override`
        # (see _base_client.py). It is not part of the public API and
        # should never be used or documented for SDK users.
        super().__init__(
            api_key=api_key,
            timeout=timeout,
            max_retries=max_retries,
            **_internal_kwargs,
        )
        self.interactions = ResponseResource(self)


class AsyncCortexaClient(AsyncBaseClient):
    """
    Asynchronous client for the Cortexa Core API. Identical interface to
    `Cortexa`, but every network call must be awaited and the client must
    be used as an `async with` context manager.

    Attributes:
        interactions: `await .interactions.create(...)` -- see
            `Cortexa.interactions`.
    """

    def __init__(
        self,
        api_key: str,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        **_internal_kwargs,
    ):
        # _internal_kwargs exists only so tests can pass `_base_url_override`
        # (see _base_client.py). It is not part of the public API and
        # should never be used or documented for SDK users.
        super().__init__(
            api_key=api_key,
            timeout=timeout,
            max_retries=max_retries,
            **_internal_kwargs,
        )
        self.interactions = AsyncResponseResource(self)

        ws_base = self.base_url.replace("http://", "ws://").replace(
            "https://", "wss://"
        )
        self._ws_url = f"{ws_base.rstrip('/')}/api/core/ws"
        self.live = LiveManager(api_key=self.api_key, ws_url=self._ws_url)


AsyncCortexa = AsyncCortexaClient
