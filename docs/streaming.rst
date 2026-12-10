
Streaming
=========

The Cortexa Enterprise Python SDK supports real-time streaming
interactions with Cortexa Enterprise Core through WebSocket connections.

Streaming allows applications to send input and receive responses
incrementally over a persistent connection.

Prerequisites
-------------

Before using streaming, ensure that:

* The Cortexa Enterprise SDK is installed.
* You have valid Cortexa Enterprise credentials.
* Your Cortexa administrator has provided the required configuration.
* Python 3.12 or later is installed.

Configure Credentials
---------------------

Set the following environment variables:

.. code-block:: bash

   export CORTEXA_APP_ID="<your-app-id>"
   export CORTEXA_CLIENT_SECRET="<your-client-secret>"
   export CORTEXA_LLM_CONFIG_ID="<your-llm-config-id>"
   export CORTEXA_CORE_BASE_URL=""

The SDK uses ``CORTEXA_CORE_BASE_URL`` by default.
Pass ``base_url`` explicitly when using a custom Core endpoint.

Create a Streaming Connection
-----------------------------

The following example demonstrates how to establish a streaming
connection, send input, and receive responses.

.. code-block:: python

   import asyncio
   import os

   from cortexa_enterprise_sdk import (
       AsyncCortexaEnterpriseClient,
       LiveConnectConfig,
   )


   async def main() -> None:
       async with AsyncCortexaEnterpriseClient(
           app_id=os.environ["CORTEXA_APP_ID"],
           client_secret=os.environ["CORTEXA_CLIENT_SECRET"],
           llm_config_id=os.environ["CORTEXA_LLM_CONFIG_ID"],
           base_url=os.getenv(
               "CORTEXA_CORE_BASE_URL",
               
           ),
           graph_name="prod",
       ) as client:
           config = LiveConnectConfig(
               response_modalities=["TEXT"],
           )

           async with client.live.connect(config=config) as session:
               await session.send(
                   input="Explain machine learning in one sentence.",
                   end_of_turn=True,
               )

               async for response in session.receive():
                   if response.text:
                       print(response.text, end="", flush=True)

                   if (
                       response.server_content
                       and response.server_content.turn_complete
                   ):
                       break


   if __name__ == "__main__":
       asyncio.run(main())

Streaming Configuration
-----------------------

Use the public ``LiveConnectConfig`` model to configure the
streaming session.

.. code-block:: python

   from cortexa_enterprise_sdk import LiveConnectConfig

   config = LiveConnectConfig(
       response_modalities=["TEXT"],
       system_instruction="Respond clearly and concisely.",
   )

Configuration options:

* ``response_modalities``: Specifies the requested response modalities.
  Defaults to ``["TEXT"]``.
* ``system_instruction``: Optional instruction for the live session.

Sending Input
-------------

Use ``session.send()`` to send input over the active WebSocket connection.

.. code-block:: python

   await session.send(
       input="Explain machine learning.",
       end_of_turn=True,
   )

The ``end_of_turn`` argument indicates whether the submitted input
completes the current user turn.

Receiving Responses
-------------------

Use ``session.receive()`` to asynchronously receive server responses.

Each response provides:

* ``response.text``: Extracts the text content.
* ``response.server_content``: Contains the server content.
* ``response.server_content.turn_complete``: Indicates completion
  of the current response turn.
* ``response.type``: Identifies the response event type.

Stop receiving messages when ``turn_complete`` is ``True`` if your
application is handling one response turn at a time.

Next Steps
----------

* :doc:`authentication` for authentication configuration.
* :doc:`quickstart` for standard SDK interactions.
* :doc:`api` for the public SDK API reference.
