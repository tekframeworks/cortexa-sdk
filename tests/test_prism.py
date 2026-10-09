"""
tests/testprism.py

Integration test verifying Cortexa Enterprise SDK prism interactions.
"""

from __future__ import annotations

import os

import pytest
from dotenv import load_dotenv

from cortexa_enterprise_sdk import CortexaEnterpriseClient

# Load variables from .env file
load_dotenv()

# Skip this entire test module if running in GitHub Actions CI where no backend server is available
pytestmark = pytest.mark.skipif(
    os.getenv("GITHUB_ACTIONS") == "true",
    reason="Skipping live integration test requiring active backend in GitHub CI",
)

CORTEXA_APP_ID = os.getenv("CORTEXA_APP_ID")
CORTEXA_CLIENT_SECRET = os.getenv("CORTEXA_CLIENT_SECRET")
BASE_URL = os.getenv("CORTEXA_CORE_BASE_URL", "http://127.0.0.1:8000")

QUERY_TEXT: str = (
    "According to the ICH Q1B photostability document in our knowledge base, "
    "why must dark controls (protected samples) be placed alongside the authentic sample during light exposure?"
)


def test_prism_event_interaction() -> None:
    """Integration test verifying prism-event interaction against a running server."""
    # Print debug info to verify variables are loaded properly inside the test
    print(f"DEBUG: App ID -> '{CORTEXA_APP_ID}'")
    print(f"DEBUG: Client Secret -> '{CORTEXA_CLIENT_SECRET}'")
    print(f"DEBUG: Base URL -> '{BASE_URL}'")

    with CortexaEnterpriseClient(
        app_id=CORTEXA_APP_ID,
        client_secret=CORTEXA_CLIENT_SECRET,
        _base_url_override=BASE_URL,
    ) as client:
        # Use entrypoint="prism-event" for detailed telemetry and module execution logs
        response = client.interactions.create(
            query=QUERY_TEXT,
            entrypoint="prism-event",
            graph_name="prod",
        )
        assert response is not None
        print(response)
