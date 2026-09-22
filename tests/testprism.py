"""
tests/test.py

Integration test verifying Cortexa Enterprise SDK interactions.
"""

from __future__ import annotations

from dotenv import load_dotenv

# Load variables from .env file
load_dotenv()

from cortexa_enterprise_sdk import CortexaEnterpriseClient

QUERY_TEXT = (
    "According to the ICH Q1B photostability document in our knowledge base, "
    "why must dark controls (protected samples) be placed alongside the authentic sample during light exposure?"
)

with CortexaEnterpriseClient() as client:
    # Use entrypoint="event" (or entrypoint="prism-event" for full detailed metadata)
    response = client.interactions.create(
        query=QUERY_TEXT,
        entrypoint="prism-event",
    )
print(response)
