
Installation
============

This guide explains how to install the Cortexa Enterprise Python SDK
in your Python environment.

Prerequisites
-------------

Before installing the SDK, ensure you have:

* Python 3.12 or later.
* Access to the Cortexa Enterprise SDK distribution package.
* The required Cortexa Enterprise credentials.

Install the SDK
---------------

Install the SDK from the provided distribution wheel:

.. code-block:: bash

   uv pip install path/to/cortexa_enterprise_sdk-0.1.0-py3-none-any.whl

Alternatively, if you use pip:

.. code-block:: bash

   pip install path/to/cortexa_enterprise_sdk-0.1.0-py3-none-any.whl

Verify Installation
-------------------

Verify that the SDK is installed successfully:

.. code-block:: bash

   python -c "import cortexa_enterprise_sdk; print('SDK installed successfully')"

Next Steps
----------

After installation, continue with:

* :doc:`authentication` to configure SDK credentials.
* :doc:`quickstart` to create your first SDK client.
