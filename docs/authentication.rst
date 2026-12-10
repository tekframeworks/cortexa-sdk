Authentication
==============

The Cortexa Enterprise Python SDK uses enterprise credentials to
authenticate requests to Cortexa Enterprise Core.

Required Credentials
--------------------

The SDK requires the following credentials:

* ``app_id``: Identifies your enterprise application.
* ``client_secret``: Authenticates your application.
* ``llm_config_id``: Identifies the configured language model.

Your Cortexa administrator provides these credentials.

Configure Environment Variables
--------------------------------

Store your credentials and enterprise Core endpoint in environment
variables rather than hardcoding them in your application.

.. code-block:: bash

   export CORTEXA_APP_ID="<your-app-id>"
   export CORTEXA_CLIENT_SECRET="<your-client-secret>"
   export CORTEXA_LLM_CONFIG_ID="<your-llm-config-id>"
   export CORTEXA_CORE_BASE_URL="<enterprise-endpoint>"

The ``CORTEXA_CORE_BASE_URL`` value is the enterprise Core API endpoint
provided by your Cortexa administrator.

The SDK does not automatically read environment variables. Read the
values from your environment and explicitly pass them to the client
constructor using the corresponding parameters.

Initialize the Synchronous Client
---------------------------------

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
       print("Client initialized successfully.")

Initialize the Asynchronous Client
----------------------------------

Asynchronous client initialization must run inside an async function.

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
           print("Client initialized successfully.")


   if __name__ == "__main__":
       asyncio.run(main())

Security Recommendations
------------------------

* Do not hardcode credentials in source code.
* Do not commit credentials to version control.
* Do not expose client secrets in logs or error messages.
* Use your organization's approved secret-management solution.
* Prefer environment variables or an approved secret manager for
  managing sensitive configuration.

Next Steps
----------

Continue with :doc:`quickstart` to make your first request using the SDK.