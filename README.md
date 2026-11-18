**Cortexa Enterprise Python SDK**, with complete support for both synchronous (`CortexaEnterpriseClient`) and asynchronous (`AsyncCortexaEnterpriseClient`) operations, dual entrypoints (`event` and `prism-event`), enterprise credentials (`app_id` and `client_secret`), live WebSocket streaming, and test execution instructions.

---

# Cortexa Enterprise Python SDK

Python SDK for the **Cortexa Enterprise Core** reasoning API. It provides robust enterprise clients (`CortexaEnterpriseClient` and `AsyncCortexaEnterpriseClient`) with support for synchronous and asynchronous blocking/non-blocking operations, dual entrypoints (`event` and `prism-event`), enterprise authentication via `app_id` and `client_secret`, automatic retries, health checks via ping, and real-time bidirectional WebSocket streaming.

---

## Table of Contents

1. [Features]
2. [Installation]
3. [Configuration]
4. [Usage Guide]
* [Synchronous Client (`event`)]
* [Asynchronous Client (`AsyncCortexaEnterpriseClient`)]
* [Prism Telemetry Event (`prism-event`)]
* [Live WebSocket API]
5. [Error Handling]
6. [Running Tests]

---

## Features

* **Synchronous & Asynchronous Support**: Fully compatible with standard blocking workflows (`CortexaEnterpriseClient`) and asynchronous coroutines (`AsyncCortexaEnterpriseClient`).
* **Enterprise Authentication**: Secure connection handshake using enterprise application credentials (`app_id` and `client_secret`).
* **Dual Core Entrypoints**: Support for standard reasoning execution (`event`) and granular telemetry/module execution logs (`prism-event`).
* **Typed Pydantic Models**: Full validation and autocomplete support for requests, responses, and session metadata.
* **Optional System Instructions**: Pass `system_prompt` on `interactions.create` to supply per-request system instructions (defaults apply when omitted).
* **Live WebSocket Streaming**: Persistent bidirectional real-time text streaming over websockets (`/api/core/graphs/{graph_name}/ws`).
* **Robust Error Handling**: Explicit exceptions for authentication failures, bad requests, rate limits, and connection drops.

---

## Installation

Add the enterprise SDK to your project using `uv` or `pip`:

```bash
uv pip install dist/cortexa_enterprise_sdk-0.1.0-py3-none-any.whl
```

---

## Configuration

Set up your environment variables (typically in a `.env` file) with your enterprise application credentials and core base URL:

```env
CORTEXA_APP_ID=your_app_id
CORTEXA_CLIENT_SECRET=your_client_secret
CORTEXA_CORE_BASE_URL=http://127.0.0.1:8000 # for Localhost testing
CORTEXA_CORE_BASE_URL=https://dev.cortexaenterprise.ai # for dev testing

```

---

## Usage Guide

### Synchronous Client (`event`)

Use `CortexaEnterpriseClient` in a synchronous context manager to interact with core reasoning graphs:

```python
from cortexa_enterprise_sdk import CortexaEnterpriseClient

CORTEXA_APP_ID = ""
CORTEXA_CLIENT_SECRET = ""
CORTEXA_LLM_CONFIG_ID = ""
# BASE_URL = ""  # Set to "" to use default production URL

QUERY_TEXT: str = (
    "According to the ICH Q1B photostability document in our knowledge base, "
    "why must dark controls (protected samples) be placed alongside the authentic sample during light exposure?"
)

with CortexaEnterpriseClient(
    app_id=CORTEXA_APP_ID,
    client_secret=CORTEXA_CLIENT_SECRET,
    llm_config_id=CORTEXA_LLM_CONFIG_ID,
    # base_url=BASE_URL,  # Uses public parameter instead of _base_url_override
) as client:
    # Print statement confirming the active target URL
    print(f"INFO: Calling API endpoint at -> {client.base_url}")

    response = client.interactions.create(
        query=QUERY_TEXT,
        entrypoint="event",
        graph_name="prod",
    )
print(response)

```

---

### Asynchronous Client (`AsyncCortexaEnterpriseClient`)

Use `AsyncCortexaEnterpriseClient` within an `asyncio` loop for non-blocking asynchronous interaction:

```python
import asyncio
import os
from dotenv import load_dotenv
from cortexa_enterprise_sdk import AsyncCortexaEnterpriseClient

load_dotenv()

async def main():
    async with AsyncCortexaEnterpriseClient(
        app_id=os.getenv("CORTEXA_APP_ID"),
        client_secret=os.getenv("CORTEXA_CLIENT_SECRET"),
        _base_url_override=os.getenv("CORTEXA_CORE_BASE_URL", "http://127.0.0.1:8000"),
    ) as client:
        response = await client.interactions.create(
            query="What is Machine Learning?",
            system_prompt="Answer in one short sentence.",
            entrypoint="event",
            graph_name="prod",
        )
        print(response.response)

asyncio.run(main())

```

---

### Prism Telemetry Event (`prism-event`)

For granular module execution logs and detailed tracing metrics, specify `entrypoint="prism-event"`:

```python
from cortexa_enterprise_sdk import CortexaEnterpriseClient

CORTEXA_APP_ID = ""
CORTEXA_CLIENT_SECRET = ""
CORTEXA_LLM_CONFIG_ID = ""
# BASE_URL = ""  # Set to "" to use default production URL

QUERY_TEXT: str = (
    "According to the ICH Q1B photostability document in our knowledge base, "
    "why must dark controls (protected samples) be placed alongside the authentic sample during light exposure?"
)

with CortexaEnterpriseClient(
    app_id=CORTEXA_APP_ID,
    client_secret=CORTEXA_CLIENT_SECRET,
    llm_config_id=CORTEXA_LLM_CONFIG_ID,
    # base_url=BASE_URL,  # Uses public parameter instead of _base_url_override
) as client:
    # Print statement confirming the active target URL
    print(f"INFO: Calling API endpoint at -> {client.base_url}")

    response = client.interactions.create(
        query=QUERY_TEXT,
        entrypoint="prism-event",
        graph_name="prod",
    )
print(response)

```

---

## Live WebSocket API

Connect over persistent WebSockets for real-time text streaming using `LiveContextManager`:

```python
import asyncio
import os
from dotenv import load_dotenv
from cortexa_enterprise_sdk._live import LiveContextManager
from cortexa_enterprise_sdk.types.live import LiveConnectConfig

load_dotenv()

BASE_URL = os.getenv("CORTEXA_CORE_BASE_URL", "http://127.0.0.1:8000")
WS_URL = f"{BASE_URL.replace('http://', 'ws://').replace('https://', 'wss://')}/api/core/graphs/prod/ws"

async def main() -> None:
    config = LiveConnectConfig(response_modalities=["TEXT"])
    turn_done_event = asyncio.Event()

    async with LiveContextManager(
        ws_url=WS_URL,
        app_id=os.getenv("CORTEXA_APP_ID"),
        client_secret=os.getenv("CORTEXA_CLIENT_SECRET"),
        config=config,
    ) as session:

        async def receive_messages() -> None:
            try:
                async for response in session.receive():
                    if response.text and response.server_content and not response.server_content.turn_complete:
                        print(response.text, end="", flush=True)
                    if response.server_content and response.server_content.turn_complete:
                        turn_done_event.set()
                        break
            except Exception as e:
                print(f"\n[Stream Error]: {e}")

        receive_task = asyncio.create_task(receive_messages())

        await session.send(
            input="Why must dark controls be placed alongside authentic samples in ICH Q1B?",
            end_of_turn=True,
        )

        await turn_done_event.wait()
        receive_task.cancel()

if __name__ == "__main__":
    asyncio.run(main())

```

---

## Error Handling

The SDK provides explicit exceptions inheriting from base error classes:

```python
import os
from dotenv import load_dotenv
from cortexa_enterprise_sdk import CortexaEnterpriseClient
from cortexa_enterprise_sdk.exceptions import (
    AuthenticationError,
    BadRequestError,
    APIConnectionError,
    RateLimitError,
)

load_dotenv()

try:
    with CortexaEnterpriseClient(
        app_id=os.getenv("CORTEXA_APP_ID"),
        client_secret=os.getenv("CORTEXA_CLIENT_SECRET"),
    ) as client:
        response = client.interactions.create(query="Hello", entrypoint="event", graph_name="prod")
except AuthenticationError:
    print("Invalid or missing enterprise credentials (App ID / Client Secret).")
except BadRequestError as e:
    print(f"Bad request received: {e}")
except APIConnectionError:
    print("Could not connect to Cortexa Enterprise Core server.")

```

---

## Running Tests

### Unit & Mocked Tests

Run unit tests via `pytest`:

```bash
uv run pytest tests/ -v

```

### Integration & Live Tests

To execute live smoke tests or integration scripts against a running Cortexa Enterprise Core instance:

```bash
# Run standard enterprise interaction test
uv run python tests/test.py

# Run prism telemetry interaction test
uv run python tests/testprism.py

# Run WebSocket streaming test
uv run python tests/testws.py

# Run live smoke test suite (requires CORTEXA_RUN_LIVE_TESTS=1)
# Windows Command Prompt:
set CORTEXA_RUN_LIVE_TESTS=1
uv run pytest tests/test_live.py -v -s

# Linux / macOS / PowerShell:
CORTEXA_RUN_LIVE_TESTS=1 uv run pytest tests/test_live.py -v -s

```