# Cortexa Enterprise Python SDK

Python SDK for interacting with Cortexa Enterprise Core through synchronous, asynchronous, and streaming interfaces. The SDK provides enterprise authentication, typed request and response models, support for both standard reasoning (`event`) and telemetry workflows (`prism-event`), and real-time WebSocket streaming.

## Features

- Synchronous client (`CortexaEnterpriseClient`)
- Asynchronous client (`AsyncCortexaEnterpriseClient`)
- Enterprise authentication using `app_id`, `client_secret`, and `llm_config_id`
- Support for both `event` and `prism-event` entrypoints
- Typed request and response models
- Real-time WebSocket streaming
- Structured error handling and retry support

## Installation

Install the SDK using `uv`:

```bash
uv pip install dist/cortexa_enterprise_sdk-0.1.0-py3-none-any.whl
```

## Authentication

Configure the required environment variables:

```bash
CORTEXA_APP_ID=<your-app-id>
CORTEXA_CLIENT_SECRET=<your-client-secret>
CORTEXA_LLM_CONFIG_ID=<your-llm-config-id>
CORTEXA_CORE_BASE_URL=<enterprise-endpoint>
```

The endpoint is provided by your Cortexa administrator.

The SDK does not automatically read these environment variables. Read them from your environment and pass them explicitly when creating a client.

## Quick Start

```python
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
        query="Hello",
        entrypoint="event",
        graph_name="prod",
    )

    print(response)
```

## Synchronous Client

Use `CortexaEnterpriseClient` for synchronous interactions.

```python
import os

from cortexa_enterprise_sdk import CortexaEnterpriseClient

CORTEXA_CORE_BASE_URL: str = os.environ["CORTEXA_CORE_BASE_URL"]

with CortexaEnterpriseClient(
    app_id=os.environ["CORTEXA_APP_ID"],
    client_secret=os.environ["CORTEXA_CLIENT_SECRET"],
    llm_config_id=os.environ["CORTEXA_LLM_CONFIG_ID"],
    base_url=CORTEXA_CORE_BASE_URL,
    app_id=CORTEXA_APP_ID,
    client_secret=CORTEXA_CLIENT_SECRET,
    llm_config_id=CORTEXA_LLM_CONFIG_ID,
    # base_url=BASE_URL,  # Uses public parameter instead of _base_url_override
) as client:
    # Print statement confirming the active target URL
    print(f"INFO: Calling API endpoint at -> {client.base_url}")

    response = client.interactions.create(
        query=QUERY_TEXT,
        query="What is machine learning?",
        entrypoint="event",
        graph_name="prod",
    )
print(response)

    print(response)
```

## Asynchronous Client

Use `AsyncCortexaEnterpriseClient` for non-blocking asynchronous interactions.

```python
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
            query="What is machine learning?",
            query="What is Machine Learning?",
            system_prompt="Answer in one short sentence.",
            entrypoint="event",
            graph_name="prod",
        )

        print(response)


if __name__ == "__main__":
    asyncio.run(main())
```

## Prism Telemetry Event

Use `prism_event()` to retrieve detailed execution and telemetry information.

```python
import os

from cortexa_enterprise_sdk import CortexaEnterpriseClient

CORTEXA_APP_ID = ""
CORTEXA_CLIENT_SECRET = ""
CORTEXA_LLM_CONFIG_ID = ""
# BASE_URL = ""  # Set to "" to use default production URL

QUERY_TEXT: str = (
    "According to the ICH Q1B photostability document in our knowledge base, "
    "why must dark controls (protected samples) be placed alongside the authentic sample during light exposure?"
)
CORTEXA_CORE_BASE_URL: str = os.environ["CORTEXA_CORE_BASE_URL"]

with CortexaEnterpriseClient(
    app_id=os.environ["CORTEXA_APP_ID"],
    client_secret=os.environ["CORTEXA_CLIENT_SECRET"],
    llm_config_id=os.environ["CORTEXA_LLM_CONFIG_ID"],
    base_url=CORTEXA_CORE_BASE_URL,
    app_id=CORTEXA_APP_ID,
    client_secret=CORTEXA_CLIENT_SECRET,
    llm_config_id=CORTEXA_LLM_CONFIG_ID,
    # base_url=BASE_URL,  # Uses public parameter instead of _base_url_override
) as client:
    response = client.interactions.prism_event(
        query="Explain machine learning.",
        graph_name="prod",
    )

    print(response)
```

## Streaming

The SDK supports real-time streaming interactions through the asynchronous client's public `live` interface.

```python
import asyncio
import os

from cortexa_enterprise_sdk import (
    AsyncCortexaEnterpriseClient,
    LiveConnectConfig,
)


async def main() -> None:
    config = LiveConnectConfig(
        response_modalities=["TEXT"],
    )

    CORTEXA_CORE_BASE_URL: str = os.environ["CORTEXA_CORE_BASE_URL"]

    async with AsyncCortexaEnterpriseClient(
        app_id=os.environ["CORTEXA_APP_ID"],
        client_secret=os.environ["CORTEXA_CLIENT_SECRET"],
        llm_config_id=os.environ["CORTEXA_LLM_CONFIG_ID"],
        base_url=CORTEXA_CORE_BASE_URL,
        graph_name="prod",
    ) as client:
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
```

For additional streaming examples and configuration options, refer to the Read the Docs documentation.

## Error Handling

The SDK provides typed exceptions for common error scenarios.

```python
import os

from cortexa_enterprise_sdk import (
    APIConnectionError,
    AuthenticationError,
    BadRequestError,
    CortexaEnterpriseClient,
)

CORTEXA_CORE_BASE_URL: str = os.environ["CORTEXA_CORE_BASE_URL"]

with CortexaEnterpriseClient(
    app_id=os.environ["CORTEXA_APP_ID"],
    client_secret=os.environ["CORTEXA_CLIENT_SECRET"],
    llm_config_id=os.environ["CORTEXA_LLM_CONFIG_ID"],
    base_url=CORTEXA_CORE_BASE_URL,
) as client:
    try:
        response = client.interactions.create(
            query="Hello",
            entrypoint="event",
            graph_name="prod",
        )

        print(response)

    except AuthenticationError:
        print("Invalid credentials.")

    except BadRequestError as exc:
        print(f"Bad request: {exc}")

    except APIConnectionError:
        print("Unable to connect to Cortexa Enterprise Core.")
```

## API Reference

The SDK documentation includes:

- Installation Guide
- Authentication Guide
- Quick Start Guide
- Streaming Guide
- API Reference

Refer to the Read the Docs site for complete documentation.

## Supported Clients

| Client | Description |
|---|---|
| `CortexaEnterpriseClient` | Synchronous enterprise client |
| `AsyncCortexaEnterpriseClient` | Asynchronous enterprise client |

## License

Copyright © Cortexa.

All rights reserved.