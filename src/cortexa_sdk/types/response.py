"""
types/response.py

Type schemas for interaction responses returned by Cortexa Core.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class PrismResponse(BaseModel):
    """The standard response object returned by Cortexa Core interactions."""

    query: str = Field(
        ..., description="The original query or prompt sent to Cortexa Core."
    )
    response: str = Field(
        ..., description="The final generated answer or execution result."
    )
