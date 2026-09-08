"""
types/response.py

Type schemas for interaction responses returned by Cortexa Core.
"""

from __future__ import annotations

import json
from typing import Any

from pydantic import BaseModel, ConfigDict


class PrismResponse(BaseModel):
    query: str
    response: str
    ai_metadata: dict[str, Any] | None = None
    decision_gate: dict[str, Any] | None = None
    intent_classifier: dict[str, Any] | None = None
    workload_classifier: dict[str, Any] | None = None
    collector: dict[str, Any] | None = None
    challenger: dict[str, Any] | None = None
    planner: dict[str, Any] | None = None
    communicator: dict[str, Any] | None = None
    composer: dict[str, Any] | None = None

    model_config = ConfigDict(extra="allow")

    def __str__(self) -> str:
        """
        If modules are cleared (standard invoke), print just the response text.
        If modules are present (invoke_prism), print the full pretty JSON payload.
        """
        if self.ai_metadata is None:
            return self.response
        return json.dumps(self.model_dump(), indent=2)

    def to_json(self, indent: int = 2) -> str:
        """Explicitly export the full response structure as a pretty-printed JSON string."""
        return json.dumps(self.model_dump(), indent=indent)
