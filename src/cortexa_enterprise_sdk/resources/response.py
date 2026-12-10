"""
resources/response.py

Manages interaction execution endpoints: standard event, detailed prism-event, and heartbeat/health check.
"""

from typing import Literal
from typing import Literal

from pydantic import ValidationError

from .._base_client import AsyncBaseClient, BaseClient
from .._base_client import AsyncBaseClient, BaseClient
from ..types.response import HeartbeatResponse, PrismResponse

EVENT_PATH = "/api/core/graphs/{graph_name}/event"
EVENT_PRISM_PATH = "/api/core/graphs/{graph_name}/prism-event"
HEARTBEAT_PATH = "/api/core/graphs/{graph_name}/ping"

EntrypointType = Literal["event", "prism-event", "heartbeat"]


def _build_payload(
    query: str,
    session_id: str | None = None,
    user_id: str | None = None,
    trace_id: str | None = None,
    system_prompt: str | None = None,
    context: list[dict[str, object]] | None = None,
    system_prompt: str | None = None,
) -> dict[str, object]:
    payload: dict[str, object] = {"query": query}
    if system_prompt is not None:
        payload["system_prompt"] = system_prompt
    if any((session_id, user_id, trace_id)):
    if context is None:
        context = []
    payload: dict[str, object] = {"query": query, "context": context}
    if system_prompt is not None:
        payload["system_prompt"] = system_prompt
    if any((session_id, user_id, trace_id)):
        payload["session_metadata"] = {
            k: v
            for k, v in [
                ("session_id", session_id),
                ("user_id", user_id),
                ("trace_id", trace_id),
            ]
            if v is not None
            k: v
            for k, v in [
                ("session_id", session_id),
                ("user_id", user_id),
                ("trace_id", trace_id),
            ]
            if v is not None
        }
    return payload


def _resolve_endpoint(entrypoint: str, graph_name: str = "default") -> str:
    paths = {
        "event": EVENT_PATH,
        "prism-event": EVENT_PRISM_PATH,
        "heartbeat": HEARTBEAT_PATH,
    }
    path = paths.get(entrypoint.lower().replace("_", "-"))
    if not path:
        raise ValueError(
            f"Invalid entrypoint '{entrypoint}'. Expected 'event', 'prism-event', or 'heartbeat'."
        )
    return path.format(graph_name=graph_name)
    paths = {
        "event": EVENT_PATH,
        "prism-event": EVENT_PRISM_PATH,
        "heartbeat": HEARTBEAT_PATH,
    }
    path = paths.get(entrypoint.lower().replace("_", "-"))
    if not path:
        raise ValueError(
            f"Invalid entrypoint '{entrypoint}'. Expected 'event', 'prism-event', or 'heartbeat'."
        )
    return path.format(graph_name=graph_name)


def _parse_response(
    data: dict[str, object], query: str, entrypoint: str
) -> PrismResponse:
    try:
        parsed = PrismResponse.model_validate(data)
    except (ValidationError, ValueError, KeyError, TypeError):
        text = str(
        text = str(
            data.get("response") or data.get("answer") or data.get("output") or ""
        )
        parsed = PrismResponse(query=str(data.get("query", query)), response=text)
        parsed = PrismResponse(query=str(data.get("query", query)), response=text)

    if entrypoint.lower().replace("_", "-") == "event":
        for field in (
            "ai_metadata",
            "decision_gate",
            "intent_classifier",
            "workload_classifier",
            "collector",
            "challenger",
            "planner",
            "communicator",
            "composer",
        ):
            setattr(parsed, field, None)
    if entrypoint.lower().replace("_", "-") == "event":
        for field in (
            "ai_metadata",
            "decision_gate",
            "intent_classifier",
            "workload_classifier",
            "collector",
            "challenger",
            "planner",
            "communicator",
            "composer",
        ):
            setattr(parsed, field, None)
    return parsed


def _parse_heartbeat(response_data: object) -> HeartbeatResponse:
    try:
        return HeartbeatResponse.model_validate(response_data)
    except (ValidationError, ValueError):
        data = response_data if isinstance(response_data, dict) else {}
        return HeartbeatResponse(
            status=str(data.get("status", "ok")),
            message=str(data.get("message", "pong")),
        )


def _parse_heartbeat(response_data: object) -> HeartbeatResponse:
    try:
        return HeartbeatResponse.model_validate(response_data)
    except (ValidationError, ValueError):
        data = response_data if isinstance(response_data, dict) else {}
        return HeartbeatResponse(
            status=str(data.get("status", "ok")),
            message=str(data.get("message", "pong")),
        )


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
        system_prompt: str | None = None,
        system_prompt: str | None = None,
        context: list[dict[str, object]] | None = None,
        entrypoint: EntrypointType = "event",
        graph_name: str = "prod",
    ) -> PrismResponse:
        payload = _build_payload(
            query,
            session_id=session_id,
            user_id=user_id,
            trace_id=trace_id,
            system_prompt=system_prompt,
        )
        return _parse_response(
            self._client.post(_resolve_endpoint(entrypoint, graph_name), json=payload),
            query,
            entrypoint,
        )
        payload = _build_payload(
            query,
            session_id=session_id,
            user_id=user_id,
            trace_id=trace_id,
            system_prompt=system_prompt,
            context=context,
        )
        return _parse_response(
            self._client.post(_resolve_endpoint(entrypoint, graph_name), json=payload),
            query,
            entrypoint,
        )

    def prism_event(
        self,
        query: str,
        *,
        session_id: str | None = None,
        user_id: str | None = None,
        trace_id: str | None = None,
        system_prompt: str | None = None,
        system_prompt: str | None = None,
        context: list[dict[str, object]] | None = None,
        graph_name: str = "prod",
    ) -> PrismResponse:
        return self.create(
            query,
            session_id=session_id,
            user_id=user_id,
            trace_id=trace_id,
            system_prompt=system_prompt,
            system_prompt=system_prompt,
            context=context,
            entrypoint="prism-event",
            graph_name=graph_name,
        )

    def heartbeat(self, graph_name: str = "prod") -> HeartbeatResponse:
        return _parse_heartbeat(
            self._client.post(_resolve_endpoint("heartbeat", graph_name), json={})
        )
        return _parse_heartbeat(
            self._client.post(_resolve_endpoint("heartbeat", graph_name), json={})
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
        system_prompt: str | None = None,
        system_prompt: str | None = None,
        context: list[dict[str, object]] | None = None,
        entrypoint: EntrypointType = "event",
        graph_name: str = "prod",
    ) -> PrismResponse:
        payload = _build_payload(
            query,
            session_id=session_id,
            user_id=user_id,
            trace_id=trace_id,
            system_prompt=system_prompt,
        )
        resp = await self._client.post(
            _resolve_endpoint(entrypoint, graph_name), json=payload
        )
        return _parse_response(resp, query, entrypoint)
        payload = _build_payload(
            query,
            session_id=session_id,
            user_id=user_id,
            trace_id=trace_id,
            system_prompt=system_prompt,
            context=context,
        )
        resp = await self._client.post(
            _resolve_endpoint(entrypoint, graph_name), json=payload
        )
        return _parse_response(resp, query, entrypoint)

    async def prism_event(
        self,
        query: str,
        *,
        session_id: str | None = None,
        user_id: str | None = None,
        trace_id: str | None = None,
        system_prompt: str | None = None,
        system_prompt: str | None = None,
        context: list[dict[str, object]] | None = None,
        graph_name: str = "prod",
    ) -> PrismResponse:
        return await self.create(
            query,
            session_id=session_id,
            user_id=user_id,
            trace_id=trace_id,
            system_prompt=system_prompt,
            system_prompt=system_prompt,
            context=context,
            entrypoint="prism-event",
            graph_name=graph_name,
        )

    async def heartbeat(self, graph_name: str = "prod") -> HeartbeatResponse:
        resp = await self._client.post(
            _resolve_endpoint("heartbeat", graph_name), json={}
        )
        return _parse_heartbeat(resp)
        resp = await self._client.post(
            _resolve_endpoint("heartbeat", graph_name), json={}
        )
        return _parse_heartbeat(resp)
