
API Reference
=============

Welcome to the Cortexa Enterprise SDK API Reference.

This documentation describes the public interfaces supported
for customer integrations.

Clients
-------

Synchronous Client
~~~~~~~~~~~~~~~~~~

.. autoclass:: cortexa_enterprise_sdk.CortexaEnterpriseClient
   :members:
   :show-inheritance:

Asynchronous Client
~~~~~~~~~~~~~~~~~~~

.. autoclass:: cortexa_enterprise_sdk.AsyncCortexaEnterpriseClient
   :members:
   :show-inheritance:


Request and Response Types
--------------------------

Prism Request
~~~~~~~~~~~~~

.. autoclass:: cortexa_enterprise_sdk.PrismRequest
   :members:

Prism Response
~~~~~~~~~~~~~~

.. autoclass:: cortexa_enterprise_sdk.PrismResponse
   :members:

Graph Mode
~~~~~~~~~~

.. autoclass:: cortexa_enterprise_sdk.types.response.GraphMode
   :members:

Session Metadata
~~~~~~~~~~~~~~~~

.. autoclass:: cortexa_enterprise_sdk.SessionMetadata
   :members:

Evidence
~~~~~~~~

.. autoclass:: cortexa_enterprise_sdk.Evidence
   :members:


Live API Types
--------------

Live Connect Configuration
~~~~~~~~~~~~~~~~~~~~~~~~~~

.. autoclass:: cortexa_enterprise_sdk.LiveConnectConfig
   :members:

Live Server Content
~~~~~~~~~~~~~~~~~~~

.. autoclass:: cortexa_enterprise_sdk.LiveServerContent
   :members:

Live Server Response
~~~~~~~~~~~~~~~~~~~~

.. autoclass:: cortexa_enterprise_sdk.LiveServerResponse
   :members:


Exceptions
----------

Base Exception
~~~~~~~~~~~~~~

.. autoexception:: cortexa_enterprise_sdk.CortexaError

Connection Error
~~~~~~~~~~~~~~~~

.. autoexception:: cortexa_enterprise_sdk.APIConnectionError

API Status Error
~~~~~~~~~~~~~~~~

.. autoexception:: cortexa_enterprise_sdk.APIStatusError

Authentication Error
~~~~~~~~~~~~~~~~~~~~

.. autoexception:: cortexa_enterprise_sdk.AuthenticationError

Bad Request Error
~~~~~~~~~~~~~~~~~

.. autoexception:: cortexa_enterprise_sdk.BadRequestError

Permission Denied Error
~~~~~~~~~~~~~~~~~~~~~~~

.. autoexception:: cortexa_enterprise_sdk.PermissionDeniedError

Not Found Error
~~~~~~~~~~~~~~~

.. autoexception:: cortexa_enterprise_sdk.NotFoundError

Rate Limit Error
~~~~~~~~~~~~~~~~

.. autoexception:: cortexa_enterprise_sdk.RateLimitError

Internal Server Error
~~~~~~~~~~~~~~~~~~~~~

.. autoexception:: cortexa_enterprise_sdk.InternalServerError


Documentation Scope
-------------------

This reference documents supported public SDK interfaces only.
Internal implementation modules are intentionally excluded.

For practical integration guidance, refer to the usage examples
and feature-specific documentation.
