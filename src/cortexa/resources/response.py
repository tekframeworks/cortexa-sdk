"""
resources/response.py

Purpose:
    This is where the SDK's `.interactions.create(...)` method lives -- the
    part of the code that knows the ACTUAL endpoint path and request/response
    shape for Cortexa's core reasoning pipeline.

    Endpoint wrapped: POST /api/core/invoke

    Splitting "resource" logic (this file) from "transport" logic
    (_base_client.py) means:
        - If Cortexa Core adds a new endpoint later (e.g. /api/core/embeddings),
          you add a new resources/embeddings.py file the same way, without
          touching the transport layer at all.
        - Each resource file stays small and focused on one endpoint.

Contains:
    - ResponseResource       : synchronous version, used by Cortexa
    - AsyncResponseResource  : async version, used by AsyncCortexa

Used by:
    - _client.py -> Cortexa.interactions = ResponseResource(self)
                    AsyncCortexa.interactions = AsyncResponseResource(self)
"""

from __future__ import annotations

from ..types.response import PrismResponse

# The real path confirmed from the Swagger UI / curl example.
INVOKE_PATH = "/api/core/invoke"


def _build_payload(
    query: str,
    session_id: str | None,
    user_id: str | None,
    trace_id: str | None,
) -> dict:
    """Shared payload-building logic used by both sync and async resources."""
    payload: dict = {"query": query}
    if session_id or user_id or trace_id:
        payload["session_metadata"] = {
            "session_id": session_id,
            "user_id": user_id,
            "trace_id": trace_id,
        }
    return payload


class ResponseResource:
    """Synchronous wrapper around POST /api/core/invoke-prism."""

    def __init__(self, client):
        # `client` here is the BaseClient (or Cortexa, which inherits it)
        self._client = client

    def create(
        self,
        query: str,
        session_id: str | None = None,
        user_id: str | None = None,
        trace_id: str | None = None,
    ) -> PrismResponse:
        """
        Sends a query to Cortexa Core and returns a fully typed PrismResponse.

        Args:
            query: The natural-language question or instruction.
            session_id: Optional - groups this request into a conversation.
            user_id: Optional - identifies the end-user.
            trace_id: Optional - for distributed tracing/debugging.

        Returns:
            PrismResponse: typed object with .content, .answer, .usage,
            .matched_intents, .trace(), and the full raw node outputs.

        Raises:
            cortexa.AuthenticationError, RateLimitError, BadRequestError,
            APIConnectionError, InternalServerError -- see _exceptions.py
        """
        payload = _build_payload(query, session_id, user_id, trace_id)
        data = self._client.post(INVOKE_PATH, json=payload)
        return PrismResponse(**data)


class AsyncResponseResource:
    """Asynchronous wrapper around POST /api/core/invoke."""

    def __init__(self, client):
        self._client = client

    async def create(
        self,
        query: str,
        session_id: str | None = None,
        user_id: str | None = None,
        trace_id: str | None = None,
    ) -> PrismResponse:
        """Async version of ResponseResource.create -- same args and behavior."""
        payload = _build_payload(query, session_id, user_id, trace_id)
        data = await self._client.post(INVOKE_PATH, json=payload)
        return PrismResponse(**data)
