Quick Start
===========

This guide demonstrates how to use the Cortexa Enterprise Python SDK
to send your first request to Cortexa Enterprise Core.

Prerequisites
-------------

Before proceeding, ensure that:

* The Cortexa Enterprise SDK is installed.
* You have valid Cortexa Enterprise credentials.

Configure Credentials
---------------------

Set the following environment variables:

.. code-block:: bash

   export CORTEXA_APP_ID="<your-app-id>"
   export CORTEXA_CLIENT_SECRET="<your-client-secret>"
   export CORTEXA_LLM_CONFIG_ID="<your-llm-config-id>"

The SDK does not automatically read environment variables. Read the
values from your environment and explicitly pass them to the client
constructor.

Create Your First Client
------------------------

Import the synchronous client and initialize it using your credentials.

.. code-block:: python

   import os

   from cortexa_enterprise_sdk import CortexaEnterpriseClient

   with CortexaEnterpriseClient(
       app_id=os.environ["CORTEXA_APP_ID"],
       client_secret=os.environ["CORTEXA_CLIENT_SECRET"],
       llm_config_id=os.environ["CORTEXA_LLM_CONFIG_ID"],
   ) as client:
       response = client.interactions.create(query="Hello")

       print(response.response)

System Prompt
-------------

.. code-block:: python

   response = client.interactions.create(
       query="Hello",
       system_prompt="Answer in Hindi but write in English.",
   )

   print(response.response)

Context Chunks
--------------

.. code-block:: python

   response = client.interactions.create(
       query="Why are dark controls used in photostability testing?",
       context=[
           {
               "content": "Dark controls are protected samples placed alongside the "
               "exposed sample to separate light effects from thermal effects.",
               "metadata": {"source": "ICH Q1B"},
           }
       ],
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
       async with AsyncCortexaEnterpriseClient(
           app_id=os.environ["CORTEXA_APP_ID"],
           client_secret=os.environ["CORTEXA_CLIENT_SECRET"],
           llm_config_id=os.environ["CORTEXA_LLM_CONFIG_ID"],
       ) as client:
           response = await client.interactions.create(
               query="What is Machine Learning?",
               system_prompt="Answer in one short sentence.",
           )

           print(response.response)


   if __name__ == "__main__":
       asyncio.run(main())

Using Prism Telemetry
---------------------

Use ``prism_event()`` to retrieve detailed execution and telemetry
information.

.. code-block:: python

   import os

   from cortexa_enterprise_sdk import CortexaEnterpriseClient

   with CortexaEnterpriseClient(
       app_id=os.environ["CORTEXA_APP_ID"],
       client_secret=os.environ["CORTEXA_CLIENT_SECRET"],
       llm_config_id=os.environ["CORTEXA_LLM_CONFIG_ID"],
   ) as client:
       response = client.interactions.prism_event(query="Explain machine learning.")

       print(response.to_json())

``prism_event()`` is a shortcut for ``create()`` with
``entrypoint="prism-event"``:

.. code-block:: python

   response = client.interactions.create(
       query="Explain machine learning.",
       entrypoint="prism-event",
   )

Heartbeat
---------

Use ``heartbeat()`` to check that Cortexa Core is reachable.

.. code-block:: python

   status = client.interactions.heartbeat()

   print(status.status, status.message)

Next Steps
----------

* :doc:`authentication` for authentication configuration.
* :doc:`streaming` for real-time WebSocket interactions.
* :doc:`api` for the public SDK API reference.
