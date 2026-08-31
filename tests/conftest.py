"""
tests/conftest.py

Purpose:
    Shared pytest fixtures used across all test files. The main thing
    defined here is `SAMPLE_RESPONSE` -- a realistic fixture of the exact
    JSON that /api/core/invoke returns, based on the real response
    captured from Swagger UI. Reusing one fixture everywhere keeps tests
    consistent and avoids copy-pasting giant JSON blobs into every test.
"""

import pytest

SAMPLE_RESPONSE = {
    "query": "What is Machine Learning",
    "response": "Machine Learning (ML) is a branch of artificial intelligence...",
    "ai_metadata": {
        "status": "completed",
        "total_input_tokens": 848,
        "total_output_tokens": 136,
        "total_tokens": 984,
        "total_time": 4.9,
    },
    "decision_gate": {
        "input": {"query": "What is Machine Learning"},
        "output": {
            "id": "fcefa296-8938-41f4-b0be-1899d66206ed",
            "decision": "allowed",
            "message": "Category: General, Risk: Low, Policy: N/A.",
        },
        "operations_log": [
            "Evaluating safety policies.",
            "Gating decision complete. ALLOWED.",
        ],
    },
    "intent_classifier": {
        "input": {"query": "What is Machine Learning"},
        "output": {
            "id": "fd0eb477-64ad-453e-bc5d-5852939f8d49",
            "matched_intents": ["Explain"],
        },
        "operations_log": ["Evaluating user intent.", "Matched: Explain."],
    },
    "workload_classifier": {
        "input": {"query": "What is Machine Learning"},
        "output": {
            "id": "4ea1114c-b171-419c-92a4-d22de8ae2873",
            "requires_rag": False,
            "requires_online_search": False,
            "requires_tool": False,
            "requires_reasoning": False,
            "confidence": 0.95,
        },
        "operations_log": ["Evaluating workload.", "Workload classification complete."],
    },
    "communicator": {
        "input": {"query": "What is Machine Learning"},
        "output": {
            "id": "ffb12fcb-a93c-488d-9e67-b24c1599114b",
            "system_prompt": "You are a domain expert...",
        },
        "operations_log": ["Preparing communicator system prompt."],
    },
    "composer": {
        "input": {"query": "What is Machine Learning"},
        "output": {
            "id": "f2bcdba1-024a-4a4b-8944-7a5e2e6e5c53",
            "answer": "Machine Learning (ML) is a branch of artificial intelligence...",
        },
        "operations_log": ["Composing and sending superprompt.", "Response obtained."],
    },
}


@pytest.fixture
def sample_response() -> dict:
    """Returns a fresh copy of the sample /invoke response JSON."""
    import copy

    return copy.deepcopy(SAMPLE_RESPONSE)
