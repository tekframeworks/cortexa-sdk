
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
-------------------------------

Store your credentials in environment variables rather than hardcoding
them in your application.

.. code-block:: bash

   CORTEXA_APP_ID=<your-app-id>
   CORTEXA_CLIENT_SECRET=<your-client-secret>
   CORTEXA_LLM_CONFIG_ID=<your-llm-config-id>

Initialize the Synchronous Client
---------------------------------

.. code-block:: python

   import os

   from cortexa_enterprise_sdk import CortexaEnterpriseClient

   with CortexaEnterpriseClient(
       app_id=os.environ["CORTEXA_APP_ID"],
       client_secret=os.environ["CORTEXA_CLIENT_SECRET"],
       llm_config_id=os.environ["CORTEXA_LLM_CONFIG_ID"],
   ) as client:
       print("Client initialized successfully.")

Initialize the Asynchronous Client
----------------------------------

.. code-block:: python

   import os

   from cortexa_enterprise_sdk import AsyncCortexaEnterpriseClient

   async with AsyncCortexaEnterpriseClient(
       app_id=os.environ["CORTEXA_APP_ID"],
       client_secret=os.environ["CORTEXA_CLIENT_SECRET"],
       llm_config_id=os.environ["CORTEXA_LLM_CONFIG_ID"],
   ) as client:
       print("Client initialized successfully.")

Security Recommendations
------------------------

* Do not hardcode credentials in source code.
* Do not commit credentials to version control.
* Do not expose client secrets in logs or error messages.
* Use your organization's approved secret-management solution.

Next Steps
----------

Continue with :doc:`quickstart` to make your first request using the SDK.
