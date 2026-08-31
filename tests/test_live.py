"""Integration smoke test for the synchronous live document lookup client."""

import os
import sys

import pytest

from cortexa_sdk import CortexaClient


@pytest.mark.skipif(
    os.getenv("CORTEXA_RUN_LIVE_TESTS") != "1",
    reason="Set CORTEXA_RUN_LIVE_TESTS=1 to run the live integration test.",
)
def test_live_document_lookup():
    with CortexaClient(api_key="test-key") as client:
        interaction = client.interactions.create(
            query=(
                "According to the ICH Q1B photostability document in our knowledge "
                "base, why must dark controls (protected samples) be placed alongside "
                "the authentic sample during light exposure?"
            )
        )

    assert interaction.content
    assert interaction.response == interaction.content

    sys.stdout.write(interaction.content)
    sys.stdout.write("\n")
    sys.stdout.flush()
