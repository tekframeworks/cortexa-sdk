Quick Start
===========

This guide demonstrates how to use the Cortexa Enterprise Python SDK
to send your first request to Cortexa Enterprise Core.

Prerequisites
-------------

Before proceeding, ensure that:

* The Cortexa Enterprise SDK is installed.
* You have valid Cortexa Enterprise credentials.
* Your Cortexa administrator has provided the required configuration,
  including the enterprise Core API endpoint.

Configure Credentials
---------------------

Set the following environment variables:

.. code-block:: bash

   export CORTEXA_APP_ID="<your-app-id>"
   export CORTEXA_CLIENT_SECRET="<your-client-secret>"
   export CORTEXA_LLM_CONFIG_ID="<your-llm-config-id>"
   export CORTEXA_CORE_BASE_URL="<enterprise-endpoint>"

The SDK does not automatically read environment variables. Read the
values from your environment and explicitly pass them to the client
constructor.

Create Your First Client
------------------------

Import the synchronous client and initialize it using your credentials.

.. code-block:: python

   import os

   from cortexa_enterprise_sdk import CortexaEnterpriseClient

   CORTEXA_CORE_BASE_URL: str = os.environ["CORTEXA_CORE_BASE_URL"]

   with CortexaEnterpriseClient(
       app_id=os.environ["CORTEXA_APP_ID"],
       client_secret=os.environ["CORTEXA_CLIENT_SECRET"],
       llm_config_id=os.environ["CORTEXA_LLM_CONFIG_ID"],
       base_url=CORTEXA_CORE_BASE_URL,
   ) as client:
       response = client.interactions.create(
           query="Hello, how can you help me?",
           entrypoint="event",
           graph_name="prod",
       )

       print(response.response)

Using the Asynchronous Client
-----------------------------

For asynchronous applications, use
``AsyncCortexaEnterpriseClient``.

.. code-block:: python

   import asyncio
   import os

   from cortexa_enterprise_sdk import AsyncCortexaEnterpriseClient


   async def main() -> None:
       CORTEXA_CORE_BASE_URL: str = os.environ["CORTEXA_CORE_BASE_URL"]

       async with AsyncCortexaEnterpriseClient(
           app_id=os.environ["CORTEXA_APP_ID"],
           client_secret=os.environ["CORTEXA_CLIENT_SECRET"],
           llm_config_id=os.environ["CORTEXA_LLM_CONFIG_ID"],
           base_url=CORTEXA_CORE_BASE_URL,
           graph_name="prod",
       ) as client:
           response = await client.interactions.create(
               query="Explain machine learning.",
               entrypoint="event",
               graph_name="prod",
           )

           print(response.response)


   if __name__ == "__main__":
       asyncio.run(main())

Using Prism Telemetry
---------------------

The SDK also supports the ``prism-event`` entrypoint for retrieving
detailed execution and telemetry information.

.. code-block:: python

   import os

   from cortexa_enterprise_sdk import CortexaEnterpriseClient

   CORTEXA_CORE_BASE_URL: str = os.environ["CORTEXA_CORE_BASE_URL"]

   with CortexaEnterpriseClient(
       app_id=os.environ["CORTEXA_APP_ID"],
       client_secret=os.environ["CORTEXA_CLIENT_SECRET"],
       llm_config_id=os.environ["CORTEXA_LLM_CONFIG_ID"],
       base_url=CORTEXA_CORE_BASE_URL,
   ) as client:
       response = client.interactions.prism_event(
           query="Explain machine learning.",
           graph_name="prod",
       )

       print(response)

Next Steps
----------

* :doc:`authentication` for authentication configuration.
* :doc:`streaming` for real-time WebSocket interactions.
* :doc:`api` for the public SDK API reference.