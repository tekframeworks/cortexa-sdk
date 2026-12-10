"""
Quick Start Example for Cortexa Enterprise SDK
"""

import os

from cortexa_enterprise_sdk import CortexaEnterpriseClient


QUERY = (
    "What is machine learning?"
)

with CortexaEnterpriseClient(
    app_id=os.getenv("CORTEXA_APP_ID"),
    client_secret=os.getenv("CORTEXA_CLIENT_SECRET"),
    llm_config_id=os.getenv("CORTEXA_LLM_CONFIG_ID"),
) as client:

    response = client.interactions.create(
        query=QUERY,
        entrypoint="event",
        graph_name="prod",
    )

    print(response)