"""
types/ping.py

Type schemas for health-check (ping) responses from Cortexa Core.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class PingResponse(BaseModel):
    """Response returned by the health-check endpoint."""

    status: str = Field(..., description="Status indicator, e.g., 'connected' or 'ok'.")
    message: str | None = Field(
        default=None, description="Optional informational message."
    )
