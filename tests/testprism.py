"""
tests/test.py

Integration test verifying Cortexa Enterprise SDK interactions.
"""

import os

from dotenv import load_dotenv

# Load variables from .env file
load_dotenv()

CORTEXA_APP_ID = os.getenv("CORTEXA_APP_ID")
CORTEXA_CLIENT_SECRET = os.getenv("CORTEXA_CLIENT_SECRET")

from cortexa_enterprise_sdk import CortexaEnterpriseClient

QUERY_TEXT = (
    "According to the ICH Q1B photostability document in our knowledge base, "
    "why must dark controls (protected samples) be placed alongside the authentic sample during light exposure?"
)

with CortexaEnterpriseClient(
    app_id=CORTEXA_APP_ID, client_secret=CORTEXA_CLIENT_SECRET
) as client:
    # Use entrypoint="event" (or entrypoint="prism-event" for full detailed metadata)
    response = client.interactions.create(
        query=QUERY_TEXT,
        entrypoint="prism-event",
    )
print(response)
