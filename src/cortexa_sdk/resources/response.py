"""
resources/response.py

Purpose:
    This is where the SDK's `.interactions.create(...)` method lives -- the
    part of the code that knows the ACTUAL endpoint path and request/response
    shape for Cortexa's core.

    Endpoint wrapped: POST /api/core/invoke

    The core handles the full reasoning pipeline internally (DecisionGate,
    Intent Classification, Router, Planner, Collector, Challenger, Communicator,
    Composer). The SDK exposes only the final response (query + answer).

    Splitting "resource" logic (this file) from "transport" logic
    (_base_client.py) means:
        - If Cortexa Core adds a new endpoint later (e.g. /api/core/embeddings),
          you add a new resources/embeddings.py file the same way, without
          touching the transport layer at all.
        - Each resource file stays small and focused on one endpoint.

Contains:
    - ResponseResource       : synchronous version, used by CortexaClient
    - AsyncResponseResource  : async version, used by AsyncCortexaClient

Used by:
    - _client.py -> CortexaClient.interactions = ResponseResource(self)
                    AsyncCortexaClient.interactions = AsyncResponseResource(self)
"""

from __future__ import annotations

from ..types.response import PrismResponse

# The endpoint that runs the full reasoning pipeline on Cortexa Core
INVOKE_PATH = "/api/core/invoke"


def _extract_text(value):
    """Normalize response payload values that may be nested or non-string."""
    if value is None:
        return None
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        for key in ("text", "response", "answer", "content", "output"):
            text = value.get(key)
            if text is not None:
                return _extract_text(text)
        return None
    if isinstance(value, list):
        if not value:
            return None
        return _extract_text(value[0])
    return str(value)


def _coerce_response_payload(data: dict, query: str) -> PrismResponse:
    """Accept both the simplified SDK shape and the older live-core payload."""
    final_query = data.get("query") or query
    final_response = (
        _extract_text(data.get("response"))
        or _extract_text(data.get("answer"))
        or _extract_text(data.get("content"))
        or _extract_text(data.get("output"))
        or ""
    )
    return PrismResponse(query=str(final_query), response=str(final_response))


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
    """Synchronous wrapper around POST /api/core/invoke."""

    def __init__(self, client):
        # `client` here is the BaseClient (or CortexaClient, which inherits it)
        self._client = client

    def create(
        self,
        query: str,
        session_id: str | None = None,
        user_id: str | None = None,
        trace_id: str | None = None,
    ) -> PrismResponse:
        """
        Sends a query to Cortexa Core and returns a typed PrismResponse.

        Args:
            query: The natural-language question or instruction.
            session_id: Optional - groups this request into a conversation.
            user_id: Optional - identifies the end-user.
            trace_id: Optional - for distributed tracing/debugging.

        Returns:
            PrismResponse: Simple typed object with query and response fields.
                query: str - The input question
                response: str - The core's final answer

        Raises:
            cortexa.AuthenticationError, RateLimitError, BadRequestError,
            APIConnectionError, InternalServerError -- see _exceptions.py
        """
        payload = _build_payload(query, session_id, user_id, trace_id)
        data = self._client.post(INVOKE_PATH, json=payload)
        return _coerce_response_payload(data, query)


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
        return _coerce_response_payload(data, query)
