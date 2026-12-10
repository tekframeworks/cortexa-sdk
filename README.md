# Cortexa Enterprise Python SDK

Python SDK for interacting with Cortexa Enterprise Core through
synchronous, asynchronous, and streaming interfaces. The SDK provides
enterprise authentication, typed request and response models, support
for both standard reasoning (`event`) and telemetry workflows
(`prism-event`), and real-time WebSocket streaming.

## Features

-   Synchronous client (`CortexaEnterpriseClient`)
-   Asynchronous client (`AsyncCortexaEnterpriseClient`)
-   Enterprise authentication using `app_id`, `client_secret`, and
    `llm_config_id`
-   Support for both `event` and `prism-event` entrypoints
-   Typed request and response models
-   Real-time WebSocket streaming
-   Structured error handling and retry support

## Installation

Install the SDK using `uv`:

``` bash
uv pip install dist/cortexa_enterprise_sdk-0.1.0-py3-none-any.whl
```

## Authentication

Configure the required environment variables:

``` bash
CORTEXA_APP_ID=<your-app-id>
CORTEXA_CLIENT_SECRET=<your-client-secret>
CORTEXA_LLM_CONFIG_ID=<your-llm-config-id>
CORTEXA_CORE_BASE_URL=<enterprise-endpoint>
```

The Cortexa Enterprise Core endpoint is provided by your Cortexa
administrator.

## Quick Start

``` python
from cortexa_enterprise_sdk import CortexaEnterpriseClient

CORTEXA_APP_ID = ""
CORTEXA_CLIENT_SECRET = ""
CORTEXA_LLM_CONFIG_ID = ""

QUERY_TEXT = (
    "Hello"
)

with CortexaEnterpriseClient(
    app_id=CORTEXA_APP_ID,
    client_secret=CORTEXA_CLIENT_SECRET,
    llm_config_id=CORTEXA_LLM_CONFIG_ID,
) as client:
    response = client.interactions.create(
        query=QUERY_TEXT,
        entrypoint="event",
        graph_name="prod",
    )

print(response)
```

## Synchronous Client

Use `CortexaEnterpriseClient` to interact with Cortexa Enterprise Core
in synchronous workflows.

``` python
from cortexa_enterprise_sdk import CortexaEnterpriseClient

CORTEXA_APP_ID = ""
CORTEXA_CLIENT_SECRET = ""
CORTEXA_LLM_CONFIG_ID = ""

QUERY_TEXT = (
    "Hello"
)

with CortexaEnterpriseClient(
    app_id=CORTEXA_APP_ID,
    client_secret=CORTEXA_CLIENT_SECRET,
    llm_config_id=CORTEXA_LLM_CONFIG_ID,
) as client:
    response = client.interactions.create(
        query=QUERY_TEXT,
        entrypoint="event",
        graph_name="prod",
    )

print(response)
```

## Asynchronous Client

Use `AsyncCortexaEnterpriseClient` for non-blocking asynchronous
interactions.

``` python
import asyncio
import os

from cortexa_enterprise_sdk import AsyncCortexaEnterpriseClient


async def main():
    async with AsyncCortexaEnterpriseClient(
        app_id=os.getenv("CORTEXA_APP_ID"),
        client_secret=os.getenv("CORTEXA_CLIENT_SECRET"),
        llm_config_id=os.getenv("CORTEXA_LLM_CONFIG_ID"),
    ) as client:
        response = await client.interactions.create(
            query="What is machine learning?",
            entrypoint="event",
            graph_name="prod",
        )

        print(response)


asyncio.run(main())
```

## Prism Telemetry Event

Use the `prism-event` entrypoint to retrieve detailed execution and
telemetry information.

``` python
response = client.interactions.create(
    query=QUERY_TEXT,
    entrypoint="prism-event",
    graph_name="prod",
)
```

## Streaming

The SDK supports real-time streaming interactions with Cortexa
Enterprise Core.

``` python
import asyncio
import os

from cortexa_enterprise_sdk.types.live import LiveConnectConfig
from cortexa_enterprise_sdk._live import LiveContextManager

BASE_URL = os.getenv("CORTEXA_CORE_BASE_URL")
WS_URL = (
    f"{BASE_URL.replace('http://', 'ws://').replace('https://', 'wss://')}"
    "/api/core/graphs/prod/ws"
)


async def main():
    config = LiveConnectConfig(response_modalities=["TEXT"])

    async with LiveContextManager(
        ws_url=WS_URL,
        app_id=os.getenv("CORTEXA_APP_ID"),
        client_secret=os.getenv("CORTEXA_CLIENT_SECRET"),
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
```

For additional streaming examples and configuration options, refer to
the Read the Docs documentation.

## Error Handling

The SDK raises typed exceptions for common error scenarios.

``` python
from cortexa_enterprise_sdk import (
    APIConnectionError,
    AuthenticationError,
    BadRequestError,
)

try:
    response = client.interactions.create(
        query="Hello",
        entrypoint="event",
        graph_name="prod",
    )

except AuthenticationError:
    print("Invalid credentials.")

except BadRequestError as exc:
    print(f"Bad request: {exc}")

except APIConnectionError:
    print("Unable to connect to Cortexa Enterprise Core.")
```

## API Reference

The SDK documentation includes:

-   Installation Guide
-   Authentication Guide
-   Quick Start Guide
-   Streaming Guide
-   API Reference

Refer to the Read the Docs site for the complete documentation.

## Supported Clients

  Client                           Description
  -------------------------------- --------------------------------
  `CortexaEnterpriseClient`        Synchronous enterprise client
  `AsyncCortexaEnterpriseClient`   Asynchronous enterprise client

## License

Copyright © Cortexa.

All rights reserved.
