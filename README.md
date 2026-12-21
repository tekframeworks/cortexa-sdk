# Cortexa Enterprise Python SDK

Python SDK for interacting with Cortexa Enterprise Core through synchronous, asynchronous, and streaming interfaces. The SDK provides enterprise authentication, typed request and response models, support for both standard reasoning (`event`) and telemetry workflows (`prism-event`), and real-time WebSocket streaming.

## Features

- Synchronous client (`CortexaEnterpriseClient`)
- Asynchronous client (`AsyncCortexaEnterpriseClient`)
- Enterprise authentication using `app_id`, `client_secret`, and `llm_config_id`
- Support for both `event` and `prism-event` entrypoints
- Graph modes: `enhanced`, `advisory`, `govern`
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

## Graph Modes

Cortexa Core picks the graph for `event` from your application's configured mode. You do not choose it in the request.

| Mode | `response.mode` | `response.response` |
|---|---|---|
| `enhanced` | `None` | Answer text (`str`) |
| `advisory` | `GraphMode.ADVISORY` | Full LLM message (`dict`) |
| `govern` | `GraphMode.ADVISORY` | Full LLM message (`dict`) |

In advisory mode, `response.response` is the complete AI message as returned by the model: content blocks, reasoning, usage, and metadata.

`prism-event` always runs the enhanced graph.

## Quick Start

```python
import os

from cortexa_enterprise_sdk import CortexaEnterpriseClient, GraphMode

with CortexaEnterpriseClient(
    app_id=os.environ["CORTEXA_APP_ID"],
    client_secret=os.environ["CORTEXA_CLIENT_SECRET"],
    llm_config_id=os.environ["CORTEXA_LLM_CONFIG_ID"],
    base_url=os.environ["CORTEXA_CORE_BASE_URL"],
) as client:
    response = client.interactions.create(query="Hello")

    if response.mode == GraphMode.ADVISORY:
        print("AI message:", response.response)
    else:
        print("Answer:", response.response)
```

## Synchronous Client

Use `CortexaEnterpriseClient` for synchronous interactions.

### System Prompt

```python
response = client.interactions.create(
    query="Hello",
    system_prompt="Answer in Hindi but write in English.",
)

print(response.response)
```

### Context Chunks

```python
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
```

## Asynchronous Client

Use `AsyncCortexaEnterpriseClient` for non-blocking asynchronous interactions.

```python
import asyncio
import os

from cortexa_enterprise_sdk import AsyncCortexaEnterpriseClient


async def main() -> None:
    async with AsyncCortexaEnterpriseClient(
        app_id=os.environ["CORTEXA_APP_ID"],
        client_secret=os.environ["CORTEXA_CLIENT_SECRET"],
        llm_config_id=os.environ["CORTEXA_LLM_CONFIG_ID"],
        base_url=os.environ["CORTEXA_CORE_BASE_URL"],
    ) as client:
        response = await client.interactions.create(
            query="What is Machine Learning?",
            system_prompt="Answer in one short sentence.",
        )

        print(response.mode, response.response)


if __name__ == "__main__":
    asyncio.run(main())
```

## Prism Telemetry Event

Use `prism_event()` to retrieve detailed execution and telemetry information. Prism always runs the enhanced graph.

```python
import os

from cortexa_enterprise_sdk import CortexaEnterpriseClient

with CortexaEnterpriseClient(
    app_id=os.environ["CORTEXA_APP_ID"],
    client_secret=os.environ["CORTEXA_CLIENT_SECRET"],
    llm_config_id=os.environ["CORTEXA_LLM_CONFIG_ID"],
    base_url=os.environ["CORTEXA_CORE_BASE_URL"],
) as client:
    response = client.interactions.prism_event(query="Explain machine learning.")

    print(response.to_json())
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

    async with AsyncCortexaEnterpriseClient(
        app_id=os.environ["CORTEXA_APP_ID"],
        client_secret=os.environ["CORTEXA_CLIENT_SECRET"],
        llm_config_id=os.environ["CORTEXA_LLM_CONFIG_ID"],
        base_url=os.environ["CORTEXA_CORE_BASE_URL"],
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

with CortexaEnterpriseClient(
    app_id=os.environ["CORTEXA_APP_ID"],
    client_secret=os.environ["CORTEXA_CLIENT_SECRET"],
    llm_config_id=os.environ["CORTEXA_LLM_CONFIG_ID"],
    base_url=os.environ["CORTEXA_CORE_BASE_URL"],
) as client:
    try:
        response = client.interactions.create(query="Hello")
        print(response.response)

    except AuthenticationError:
        print("Invalid credentials.")

    except BadRequestError as exc:
        print(f"Bad request: {exc}")

    except APIConnectionError:
        print("Unable to connect to Cortexa Enterprise Core.")
```

## Examples

`sdk_test.ipynb` runs the query, system prompt, context, and prism examples against a local Cortexa Core.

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
