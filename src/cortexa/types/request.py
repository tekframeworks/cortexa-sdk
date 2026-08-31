"""
types/request.py

Purpose:
    Defines the shape of data the SDK SENDS to the Cortexa Core API.
    These Pydantic models mirror the exact JSON body expected by:

        POST /api/core/invoke

    Example raw JSON this maps to:
        {
          "query": "What is Machine Learning",
          "session_metadata": {
            "session_id": "string",
            "user_id": "string",
            "trace_id": "string"
          }
        }

Why Pydantic instead of plain dicts:
    - Validates data BEFORE it's sent over the network (fail fast, locally)
    - Auto-generates clear error messages if a field has the wrong type
    - Gives IDE autocomplete when building requests programmatically

Used by:
    - resources/response.py -> builds a PrismRequest before calling .post()
"""

from __future__ import annotations

from pydantic import BaseModel


class SessionMetadata(BaseModel):
    """
    Optional metadata that ties a request to a specific user/session/trace.

    Fields:
        session_id: Groups multiple requests into one conversation/session.
        user_id:    Identifies which end-user is making the request.
        trace_id:   Useful for distributed tracing / debugging across services.
    """

    session_id: str | None = None
    user_id: str | None = None
    trace_id: str | None = None


class PrismRequest(BaseModel):
    """
    The full request body sent to /api/core/invoke.

    Fields:
        query: The user's natural-language question or instruction.
        session_metadata: Optional context (see SessionMetadata above).
    """

    query: str
    session_metadata: SessionMetadata | None = None
