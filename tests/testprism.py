"""
tests/test.py

Integration test verifying Cortexa Enterprise SDK interactions and heartbeat.
"""

import os

from dotenv import load_dotenv

from cortexa_enterprise_sdk import CortexaEnterpriseClient

# Load variables from .env file
load_dotenv()

BASE_URL: str = os.getenv("CORTEXA_LOCAL_URL", "http://127.0.0.1:8000")
CORTEXA_APP_ID: str = os.getenv("CORTEXA_APP_ID", "")
CORTEXA_CLIENT_SECRET: str = os.getenv("CORTEXA_CLIENT_SECRET", "")

# Print debug info to verify variables are loaded properly
print(f"DEBUG: App ID -> '{CORTEXA_APP_ID}'")
print(f"DEBUG: Client Secret -> '{CORTEXA_CLIENT_SECRET}'")
print(f"DEBUG: Base URL -> '{BASE_URL}'")

QUERY_TEXT: str = (
    "According to the ICH Q1B photostability document in our knowledge base, "
    "why must dark controls (protected samples) be placed alongside the authentic sample during light exposure?"
)

with CortexaEnterpriseClient(
    app_id=CORTEXA_APP_ID,
    client_secret=CORTEXA_CLIENT_SECRET,
) as client:
    # 1. Test Heartbeat (GET request)
    print("\n--- Testing Heartbeat ---")
    heartbeat_response = client.heartbeat.heartbeat()
    print(heartbeat_response)

    # 2. Test Standard Interaction (POST request)
    print("\n--- Testing Interaction Create ---")
    response = client.interactions.create(
        query=QUERY_TEXT,
        entrypoint="prism-event",
    )
    print(response)
