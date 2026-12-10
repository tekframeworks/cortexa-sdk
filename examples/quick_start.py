"""
Quick Start Example for Cortexa Enterprise SDK
"""

import os

from cortexa_enterprise_sdk import CortexaEnterpriseClient

QUERY = "What is machine learning?"


def main() -> None:
    """Run a basic synchronous interaction with Cortexa Enterprise Core."""
    with CortexaEnterpriseClient(
        app_id=os.environ["CORTEXA_APP_ID"],
        client_secret=os.environ["CORTEXA_CLIENT_SECRET"],
        llm_config_id=os.environ["CORTEXA_LLM_CONFIG_ID"],
        base_url=os.environ["CORTEXA_CORE_BASE_URL"],
    ) as client:
        response = client.interactions.create(
            query=QUERY,
            entrypoint="event",
            graph_name="prod",
        )

        print(response)


if __name__ == "__main__":
    main()
