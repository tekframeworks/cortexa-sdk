"""
types/response.py

Purpose:
    Defines the response model returned by Cortexa Core's /api/core/invoke
    endpoint.

    The SDK exposes only the user-facing response fields to keep the API simple:
        - query: The user's input query
        - response: The final answer from the core

    The core handles the entire reasoning pipeline internally:
        FastAPI -> Prepare -> DecisionGate -> Intent Classifier / Router
                -> (Planner / Collector / Challenger, conditionally)
                -> Join Composer -> Communicator -> Composer -> Finalize

    The SDK user doesn't need to know about these internal details -- they just
    get the final response typed and validated.

Used by:
    - resources/response.py -> parses the raw JSON into PrismResponse
    - _client.py (indirectly, via ResponseResource)
"""

from __future__ import annotations

from pydantic import BaseModel


class PrismResponse(BaseModel):
    """
    The response returned by client.interactions.create(...).

    Simple and clean -- just the query and the answer. The core handles
    all the reasoning pipeline complexity internally.

    Example:
        with CortexaClient(api_key="sk-...") as client:
            response = client.interactions.create(query="What is ML?")
            print(response.query)       # "What is ML?"
            print(response.response)    # "Machine learning is..."
    """

    query: str
    response: str
