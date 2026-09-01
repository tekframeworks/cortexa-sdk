"""
types/ping.py

Purpose:
    Lightweight response models for the SDK's health check (ping) feature.

    Used for verifying that the SDK can connect to Cortexa Core at
    CORTEXA_CORE_BASE_URL. This is NOT part of the main interaction
    pipeline -- it's a simple connectivity check.

Used by:
    - resources/ping.py -> calls the core's ping endpoint
    - _client.py (indirectly, via PingResource)
"""

from __future__ import annotations

from pydantic import BaseModel


class PingResponse(BaseModel):
    """
    Response from the core's ping endpoint.

    Indicates that the SDK successfully connected to Cortexa Core.
    """

    status: str  # e.g., "connected", "ok", "pong"
    message: str | None = None
