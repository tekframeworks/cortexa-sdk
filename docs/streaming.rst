
Streaming
=========

The Cortexa Enterprise Python SDK supports real-time streaming
interactions with Cortexa Enterprise Core through WebSocket connections.

Streaming allows applications to send input and receive responses
incrementally.

Prerequisites
-------------

Before using streaming, ensure that:

* The Cortexa Enterprise SDK is installed.
* You have valid Cortexa Enterprise credentials.
* Your Cortexa administrator has provided the Core endpoint.

Configure Credentials
---------------------

Set the following environment variables:

.. code-block:: bash

   CORTEXA_APP_ID=<your-app-id>
   CORTEXA_CLIENT_SECRET=<your-client-secret>
   CORTEXA_CORE_BASE_URL=<enterprise-endpoint>

Create a Streaming Connection
-----------------------------

The following example demonstrates how to establish a streaming
connection and receive responses.

.. code-block:: python

   import asyncio
   import os

   from cortexa_enterprise_sdk.types.live import LiveConnectConfig
   from cortexa_enterprise_sdk._live import LiveContextManager


   async def main():
       base_url = os.environ["CORTEXA_CORE_BASE_URL"]

       ws_url = (
           f"{base_url.replace('http://', 'ws://').replace('https://', 'wss://')}"
           "/api/core/graphs/prod/ws"
       )

       config = LiveConnectConfig(
           response_modalities=["TEXT"]
       )

       async with LiveContextManager(
           ws_url=ws_url,
           app_id=os.environ["CORTEXA_APP_ID"],
           client_secret=os.environ["CORTEXA_CLIENT_SECRET"],
           config=config,
       ) as session:

           await session.send(
               input="Explain machine learning in one sentence.",
               end_of_turn=True,
           )

           async for response in session.receive():
               if response.text:
                   print(response.text)


   asyncio.run(main())

Streaming Configuration
-----------------------

Use ``LiveConnectConfig`` to configure the streaming session.

For example:

.. code-block:: python

   config = LiveConnectConfig(
       response_modalities=["TEXT"]
   )

The supported configuration options depend on the SDK's
``LiveConnectConfig`` model.

Next Steps
----------

* :doc:`authentication` for authentication configuration.
* :doc:`quickstart` for standard SDK interactions.
* :doc:`api` for the public SDK API reference.
