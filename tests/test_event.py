"""
tests/test_prism.py

Integration test verifying Cortexa Enterprise SDK prism interactions
against a running API server.
"""

import pytest

from cortexa_enterprise_sdk import CortexaEnterpriseClient

CORTEXA_APP_ID = "test_app_id"
CORTEXA_CLIENT_SECRET = "test_client_secret"
CORTEXA_LLM_CONFIG_ID = "test_llm_config_id"

QUERY_TEXT = (
    "According to the ICH Q1B photostability document in our knowledge base, "
    "why must dark controls (protected samples) be placed alongside "
    "the authentic sample during light exposure?"
)


@pytest.mark.skip(reason="Integration test requires a running API server")
def test_prism_event_interaction():
    """Test prism-event interaction against a running API server."""

    with CortexaEnterpriseClient(
        app_id=CORTEXA_APP_ID,
        client_secret=CORTEXA_CLIENT_SECRET,
        llm_config_id=CORTEXA_LLM_CONFIG_ID,
    ) as client:
        response = client.interactions.create(
            query=QUERY_TEXT,
            entrypoint="prism-event",
            graph_name="prod",
        )

    assert response is not None
