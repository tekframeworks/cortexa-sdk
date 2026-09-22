"""
resources/response.py

Manages interaction execution endpoints: standard event and detailed prism-event.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Literal

from pydantic import ValidationError

from ..types.response import PrismResponse

if TYPE_CHECKING:
    from .._base_client import AsyncBaseClient, BaseClient

# Core API Endpoint Routes
INVOKE_PATH = "/api/core/event"
INVOKE_PRISM_PATH = "/api/core/prism-event"

EntrypointType = Literal["event", "prism-event"]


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
    if entrypoint in ("event", "invoke"):
        return INVOKE_PATH
    if entrypoint in ("prism-event", "invoke_prism"):
        return INVOKE_PRISM_PATH
    raise ValueError(
        f"Invalid entrypoint '{entrypoint}'. Expected 'event', 'prism-event', 'invoke', or 'invoke_prism'."
    )


def _parse_response(data: dict[str, Any], query: str, entrypoint: str) -> PrismResponse:
    """Parse JSON response into PrismResponse model cleanly without side effects."""
    try:
        parsed = PrismResponse.model_validate(data)
    except (ValidationError, ValueError, KeyError, TypeError):
        text = data.get("response") or data.get("answer") or data.get("output") or ""
        parsed = PrismResponse(query=data.get("query", query), response=str(text))

    if entrypoint == "event":
        parsed.ai_metadata = None
        parsed.decision_gate = None
        parsed.intent_classifier = None
        parsed.workload_classifier = None
        parsed.collector = None
        parsed.challenger = None
        parsed.planner = None
        parsed.communicator = None
        parsed.composer = None

    return parsed


class ResponseResource:
    """Synchronous resource for Cortexa Enterprise Core interactions."""

    def __init__(self, client: BaseClient) -> None:
        self._client = client

    def create(
        self,
        query: str,
        *,
        session_id: str | None = None,
        user_id: str | None = None,
        trace_id: str | None = None,
        entrypoint: EntrypointType = "event",
    ) -> PrismResponse:
        payload = _build_payload(query, session_id, user_id, trace_id)
        endpoint = _resolve_endpoint(entrypoint)
        response_data = self._client.post(endpoint, json=payload)
        return _parse_response(response_data, query, entrypoint)

    def prism_event(
        self,
        query: str,
        *,
        session_id: str | None = None,
        user_id: str | None = None,
        trace_id: str | None = None,
    ) -> PrismResponse:
        """Convenience alias for create(..., entrypoint="prism-event")."""
        return self.create(
            query,
            session_id=session_id,
            user_id=user_id,
            trace_id=trace_id,
            entrypoint="prism-event",
        )


class AsyncResponseResource:
    """Asynchronous resource for Cortexa Enterprise Core interactions."""

    def __init__(self, client: AsyncBaseClient) -> None:
        self._client = client

    async def create(
        self,
        query: str,
        *,
        session_id: str | None = None,
        user_id: str | None = None,
        trace_id: str | None = None,
        entrypoint: EntrypointType = "event",
    ) -> PrismResponse:
        payload = _build_payload(query, session_id, user_id, trace_id)
        endpoint = _resolve_endpoint(entrypoint)
        response_data = await self._client.post(endpoint, json=payload)
        return _parse_response(response_data, query, entrypoint)

    async def prism_event(
        self,
        query: str,
        *,
        session_id: str | None = None,
        user_id: str | None = None,
        trace_id: str | None = None,
    ) -> PrismResponse:
        """Async convenience alias for create(..., entrypoint="prism-event")."""
        return await self.create(
            query,
            session_id=session_id,
            user_id=user_id,
            trace_id=trace_id,
            entrypoint="prism-event",
        )
