"""
types/response.py

Purpose:
    Defines the shape of data the SDK RECEIVES back from the Cortexa Core
    API. Each model here maps 1:1 to a node in the Cortexa LangGraph
    orchestration pipeline (see the architecture diagram):

        FastAPI -> Prepare -> DecisionGate -> Intent Classifier / Router
                -> (Planner / Collector / Challenger, conditionally)
                -> Join Composer -> Communicator -> Composer -> Finalize

    JSON field  <->  LangGraph node  <->  Pydantic model
    ----------------------------------------------------
    decision_gate        DecisionGate         DecisionGate
    intent_classifier    Intent Classifier    IntentClassifier
    workload_classifier  Router               WorkloadClassifier
    communicator         Communicator         Communicator
    composer             Composer             Composer
    response (top-level) Finalize's output    PrismResponse.response

Why this matters for the SDK user:
    Instead of digging through a giant raw dict like:
        data["composer"]["output"]["answer"]
    they get typed, autocompleting Python objects:
        response.composer.output.answer
    or simpler convenience shortcuts:
        response.content
        response.answer

Used by:
    - resources/response.py -> parses the raw JSON into PrismResponse
    - _client.py (indirectly, via ResponseResource)
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, model_validator

# ---------------------------------------------------------------------------
# Shared / cross-node building blocks
# ---------------------------------------------------------------------------


class AIMetadata(BaseModel):
    """
    Aggregated token usage and timing across ALL model calls made during
    this request (Nova Lite gating/classification calls + the final
    GPT-120 composer call).

    Useful for:
        - Cost tracking / billing per API key
        - Performance monitoring (total_time)
    """

    status: str
    total_input_tokens: int
    total_output_tokens: int
    total_tokens: int
    total_time: float


# ---------------------------------------------------------------------------
# DecisionGate node  (safety / policy gating, runs on Nova Lite)
# ---------------------------------------------------------------------------


class DecisionGateOutput(BaseModel):
    id: str
    decision: str  # e.g. "allowed", "caution", "blocked"
    message: str


class DecisionGate(BaseModel):
    input: dict[str, Any]
    output: DecisionGateOutput
    operations_log: list[str]


# ---------------------------------------------------------------------------
# Intent Classifier node  (what is the user trying to do?)
# ---------------------------------------------------------------------------


class IntentClassifierOutput(BaseModel):
    id: str
    matched_intents: list[str]


class IntentClassifier(BaseModel):
    input: dict[str, Any]
    output: IntentClassifierOutput
    operations_log: list[str]


# ---------------------------------------------------------------------------
# Router / Workload Classifier node  (decides which branches to activate)
# ---------------------------------------------------------------------------


class WorkloadClassifierOutput(BaseModel):
    id: str
    requires_rag: bool
    requires_online_search: bool
    requires_tool: bool
    requires_reasoning: bool
    confidence: float


class WorkloadClassifier(BaseModel):
    input: dict[str, Any]
    output: WorkloadClassifierOutput
    operations_log: list[str]


# ---------------------------------------------------------------------------
# Communicator node  (builds the system prompt for the final LLM call)
# ---------------------------------------------------------------------------


class CommunicatorOutput(BaseModel):
    id: str
    system_prompt: str


class Communicator(BaseModel):
    input: dict[str, Any]
    output: CommunicatorOutput
    operations_log: list[str]


# ---------------------------------------------------------------------------
# Composer node  (final LLM call - GPT-120 - produces the answer)
# ---------------------------------------------------------------------------


class ComposerOutput(BaseModel):
    id: str
    answer: str


class Composer(BaseModel):
    input: dict[str, Any]
    output: ComposerOutput
    operations_log: list[str]


# ---------------------------------------------------------------------------
# Optional / conditional nodes
#
# These only appear in the raw JSON when the Router decides
# requires_reasoning=True (-> Planner), requires_rag=True (-> Collector),
# or when the Collector's results get challenged (-> Challenger).
# They are modeled loosely (Dict[str, Any]) for now since their exact
# schemas aren't finalized yet -- tighten these into full models once
# Cortexa Core's schema for them is confirmed, the same way DecisionGate
# etc. were modeled above.
# ---------------------------------------------------------------------------


class Planner(BaseModel):
    input: dict[str, Any] | None = None
    output: dict[str, Any] | None = None
    operations_log: list[str] | None = None


class Collector(BaseModel):
    input: dict[str, Any] | None = None
    output: dict[str, Any] | None = None
    operations_log: list[str] | None = None


class Challenger(BaseModel):
    input: dict[str, Any] | None = None
    output: dict[str, Any] | None = None
    operations_log: list[str] | None = None


# ---------------------------------------------------------------------------
# Top-level response returned by POST /api/core/invoke
# ---------------------------------------------------------------------------


class PrismResponse(BaseModel):
    """
    The full, typed response returned by client.interactions.create(...).

    The current endpoint may return a compact response containing an
    ``orchestrator_id`` and ``answer``. Older detailed responses may also
    contain the pipeline node data below.

    Present only when their branch was triggered by the Router:
        planner, collector, challenger
    """

    query: str | None = None
    response: str | None = None
    answer: str | None = None
    orchestrator_id: str | None = None
    ai_metadata: AIMetadata | None = None
    decision_gate: DecisionGate | None = None
    intent_classifier: IntentClassifier | None = None
    workload_classifier: WorkloadClassifier | None = None
    communicator: Communicator | None = None
    composer: Composer | None = None

    # Conditional / future-proofed fields (see note above)
    planner: Planner | None = None
    collector: Collector | None = None
    challenger: Challenger | None = None

    @model_validator(mode="after")
    def populate_answer_from_composer(self) -> PrismResponse:
        """Keep the answer convenience field compatible with old responses."""
        if self.answer is None and self.composer is not None:
            self.answer = self.composer.output.answer
        return self

    # -----------------------------------------------------------------
    # Convenience properties -- these give the SDK its "OpenAI-style"
    # ergonomics, e.g. response.content instead of response.response
    # -----------------------------------------------------------------

    @property
    def content(self) -> str | None:
        """Shortcut for the final answer in either response format."""
        return (
            self.response
            or self.answer
            or (self.composer.output.answer if self.composer else None)
        )

    @property
    def usage(self) -> AIMetadata | None:
        """Token/time usage for this request, for billing/monitoring."""
        return self.ai_metadata

    @property
    def matched_intents(self) -> list[str]:
        """Convenience accessor for the Intent Classifier's output."""
        if self.intent_classifier is None:
            return []
        return self.intent_classifier.output.matched_intents

    @property
    def was_allowed(self) -> bool:
        """True if DecisionGate allowed this request through."""
        return bool(
            self.decision_gate
            and self.decision_gate.output.decision.lower() in ("allowed", "allow")
        )

    def trace(self) -> list[str]:
        """
        Flattens operations_log from every executed node, in pipeline
        order, mirroring the LangGraph diagram. Handy for debugging or
        printing a human-readable execution trace:

            for line in response.trace():
                print(line)
        """
        nodes = [
            ("DecisionGate", self.decision_gate),
            ("IntentClassifier", self.intent_classifier),
            ("WorkloadClassifier(Router)", self.workload_classifier),
            ("Planner", self.planner),
            ("Collector", self.collector),
            ("Challenger", self.challenger),
            ("Communicator", self.communicator),
            ("Composer", self.composer),
        ]
        lines: list[str] = []
        for name, node in nodes:
            if node is None:
                continue

            operations_log = getattr(node, "operations_log", None) or []
            for entry in operations_log:
                lines.append(f"[{name}] {entry}")
        return lines
