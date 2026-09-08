import os

from cortexa_sdk import CortexaClient

API_KEY = os.getenv("CORTEXA_API_KEY", "test-key")
QUERY_TEXT = (
    "According to the ICH Q1B photostability document in our knowledge base, "
    "why must dark controls (protected samples) be placed alongside the authentic sample during light exposure?"
)

with CortexaClient(api_key=API_KEY) as client:
    response = client.interactions.create(
        query=QUERY_TEXT,
        entrypoint="invoke_prism",
    )

    # Printing the object directly triggers the SDK's built-in JSON formatter (__str__)
    print(response)
