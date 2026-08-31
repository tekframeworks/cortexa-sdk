"""Gemini-style live sessions backed by a persistent WebSocket connection."""

import json
from collections.abc import AsyncIterator
from typing import Any

from websockets.asyncio.client import connect

from .types.live import LiveConnectConfig, LiveServerContent, LiveServerResponse


class LiveSession:
    """Bidirectional read/write session over an active WebSocket."""

    def __init__(
        self,
        websocket: Any,
        config: LiveConnectConfig | None,
    ):
        self._ws = websocket
        self._config = config

    async def send(
        self,
        input: str | None = None,
        end_of_turn: bool = True,
        metadata: dict[str, Any] | None = None,
        *,
        text: str | None = None,
    ) -> None:
        """Send text input over the persistent live connection."""
        prompt = input if input is not None else text
        if prompt is None:
            raise ValueError("send() requires input")

        payload = {
            "input": prompt,
            "end_of_turn": end_of_turn,
            "metadata": metadata or {},
            "config": self._config.model_dump() if self._config else None,
        }
        await self._ws.send(json.dumps(payload))

    async def receive(self) -> AsyncIterator[LiveServerResponse]:
        """Yield parsed responses until the server closes the connection."""
        async for message in self._ws:
            if isinstance(message, bytes):
                message = message.decode("utf-8")

            raw_json = json.loads(message)
            yield LiveServerResponse(
                type=raw_json.get("type", "server_content"),
                server_content=LiveServerContent(**raw_json.get("server_content", {})),
                raw_data=raw_json,
            )


class LiveContextManager:
    """Async context manager for a persistent live WebSocket session."""

    def __init__(
        self,
        ws_url: str,
        api_key: str,
        config: LiveConnectConfig | None,
    ):
        self.ws_url = ws_url
        self.api_key = api_key
        self.config = config
        self._ws: Any = None

    async def __aenter__(self) -> LiveSession:
        self._ws = await connect(
            self.ws_url,
            additional_headers={"Authorization": f"Bearer {self.api_key}"},
        )
        return LiveSession(self._ws, self.config)

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self._ws:
            await self._ws.close()


class LiveManager:
    """Namespace for opening Gemini-style live sessions."""

    def __init__(self, api_key: str, ws_url: str):
        self._api_key = api_key
        self._ws_url = ws_url

    def connect(
        self,
        config: LiveConnectConfig | None = None,
    ) -> LiveContextManager:
        return LiveContextManager(
            self._ws_url,
            self._api_key,
            config,
        )
