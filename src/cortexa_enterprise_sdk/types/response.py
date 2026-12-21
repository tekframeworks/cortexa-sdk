"""
types/response.py

Type schemas for interaction responses returned by Cortexa Core.
"""

import json
from enum import StrEnum

from pydantic import BaseModel, ConfigDict


class GraphMode(StrEnum):
    ENHANCED = "enhanced"
    ADVISORY = "advisory"
    GOVERN = "govern"


class PrismResponse(BaseModel):
    query: str
    response: str | dict[str, object]
    mode: GraphMode | None = None
    ai_metadata: dict[str, object] | None = None
    decision_gate: dict[str, object] | None = None
    intent_classifier: dict[str, object] | None = None
    workload_classifier: dict[str, object] | None = None
    collector: dict[str, object] | None = None
    challenger: dict[str, object] | None = None
    planner: dict[str, object] | None = None
    communicator: dict[str, object] | None = None
    composer: dict[str, object] | None = None

    model_config = ConfigDict(extra="allow")

    def __str__(self) -> str:
        return (
            str(self.response)
            if self.ai_metadata is None
            else json.dumps(self.model_dump(), indent=2)
        )

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.model_dump(), indent=indent)


class HeartbeatResponse(BaseModel):
    status: str
    message: str

    model_config = ConfigDict(extra="allow")

    def __str__(self) -> str:
        return json.dumps(self.model_dump(), indent=2)

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.model_dump(), indent=indent)
