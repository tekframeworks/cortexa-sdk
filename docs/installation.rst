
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

Create a Virtual Environment
----------------------------

Using ``uv`` is recommended for managing your Python environment.

.. code-block:: bash

   uv venv
   source .venv/bin/activate

On Windows PowerShell, activate the environment using:

.. code-block:: powershell

   .venv\Scripts\Activate.ps1

Install the SDK
---------------

Install the SDK from the distribution wheel provided by your
organization.

Using ``uv``:

.. code-block:: bash

   uv pip install path/to/cortexa_enterprise_sdk-<version>-py3-none-any.whl

Alternatively, using ``pip``:

.. code-block:: bash

   pip install path/to/cortexa_enterprise_sdk-<version>-py3-none-any.whl

Replace the example wheel filename and path with the actual
distribution package provided to you.

Verify Installation
-------------------

Verify that the SDK is installed successfully:

.. code-block:: bash

   python -c "import cortexa_enterprise_sdk; print('SDK installed successfully')"

You can also check the installed SDK version:

.. code-block:: bash

   python -c "from cortexa_enterprise_sdk import __version__; print(__version__)"

Next Steps
----------

After installation, continue with:

* :doc:`authentication` to configure SDK credentials.
* :doc:`quickstart` to create your first SDK client.
* :doc:`streaming` to integrate real-time WebSocket communication.
