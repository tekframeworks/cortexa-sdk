"""
resources/response.py

Manages interaction execution endpoints: standard invoke and detailed Prism invoke.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Literal

from pydantic import ValidationError

from ..types.response import PrismResponse

if TYPE_CHECKING:
    from .._base_client import AsyncBaseClient, BaseClient

# Core API Endpoint Routes
INVOKE_PATH = "/api/core/invoke"
INVOKE_PRISM_PATH = "/api/core/invoke-prism"

EntrypointType = Literal["invoke", "invoke_prism"]


def _build_payload(
    query: str,
    session_id: str | None = None,
    user_id: str | None = None,
    trace_id: str | None = None,
) -> dict[str, Any]:
    """Construct request payload with optional session metadata."""
    payload: dict[str, Any] = {"query": query}
    if session_id or user_id or trace_id:
        payload["session_metadata"] = {
            "session_id": session_id,
            "user_id": user_id,
            "trace_id": trace_id,
        }
    return payload


def _resolve_endpoint(entrypoint: str) -> str:
    """Resolve endpoint path from entrypoint string."""
    if entrypoint == "invoke_prism":
        return INVOKE_PRISM_PATH
    if entrypoint == "invoke":
        return INVOKE_PATH
    raise ValueError(
        f"Invalid entrypoint '{entrypoint}'. Expected 'invoke' or 'invoke_prism'."
    )


def _parse_response(data: dict[str, Any], query: str) -> PrismResponse:
    """Parse JSON response into PrismResponse model with fallback handling."""
    try:
        return PrismResponse.model_validate(data)
    except (ValidationError, ValueError, KeyError, TypeError):
        # Fallback for standard or legacy endpoint shapes
        text = data.get("response") or data.get("answer") or data.get("output") or ""
        return PrismResponse(query=data.get("query", query), response=str(text))


class ResponseResource:
    """Synchronous resource for Cortexa Core interactions."""

    def __init__(self, client: BaseClient) -> None:
        self._client = client

    def create(
        self,
        query: str,
        *,
        session_id: str | None = None,
        user_id: str | None = None,
        trace_id: str | None = None,
        entrypoint: EntrypointType = "invoke",
    ) -> PrismResponse:
        """
        Send a query to Cortexa Core.

        Args:
            query: The user prompt or instruction.
            session_id: Optional session identifier for conversation tracking.
            user_id: Optional end-user identifier.
            trace_id: Optional correlation ID for distributed tracing.
            entrypoint: Target endpoint to execute. Accepts "invoke" (default) or "invoke_prism".
        """
        payload = _build_payload(query, session_id, user_id, trace_id)
        endpoint = _resolve_endpoint(entrypoint)
        response_data = self._client.post(endpoint, json=payload)
        return _parse_response(response_data, query)

    def invoke_prism(
        self,
        query: str,
        *,
        session_id: str | None = None,
        user_id: str | None = None,
        trace_id: str | None = None,
    ) -> PrismResponse:
        """Convenience alias for create(..., entrypoint="invoke_prism")."""
        return self.create(
            query,
            session_id=session_id,
            user_id=user_id,
            trace_id=trace_id,
            entrypoint="invoke_prism",
        )


class AsyncResponseResource:
    """Asynchronous resource for Cortexa Core interactions."""

    def __init__(self, client: AsyncBaseClient) -> None:
        self._client = client

    async def create(
        self,
        query: str,
        *,
        session_id: str | None = None,
        user_id: str | None = None,
        trace_id: str | None = None,
        entrypoint: EntrypointType = "invoke",
    ) -> PrismResponse:
        """Async variant of ResponseResource.create."""
        payload = _build_payload(query, session_id, user_id, trace_id)
        endpoint = _resolve_endpoint(entrypoint)
        response_data = await self._client.post(endpoint, json=payload)
        return _parse_response(response_data, query)

    async def invoke_prism(
        self,
        query: str,
        *,
        session_id: str | None = None,
        user_id: str | None = None,
        trace_id: str | None = None,
    ) -> PrismResponse:
        """Async convenience alias for create(..., entrypoint="invoke_prism")."""
        return await self.create(
            query,
            session_id=session_id,
            user_id=user_id,
            trace_id=trace_id,
            entrypoint="invoke_prism",
        )
