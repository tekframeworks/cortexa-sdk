# cortexa-sdk
Python SDK for the Cortexa Core reasoning API. It gives you a Gemini-style client (client.interactions.create(...)) on top of Cortexa's /api/core/invoke endpoint, with typed responses, sync + async support, websocket, automatic retries, and clean error handling.
# Cortexa Python SDK

Python SDK for the **Cortexa Core** reasoning API. It provides a client (`client.interactions.create(...)`) with support for sync and async operations, dual entrypoints (`invoke` and `invoke_prism`), automatic retries, health checks via ping, robust error handling, and bidirectional live WebSockets.

Install with `uv add cortexa-sdk`, then import the SDK using the valid Python identifier `cortexa_sdk`:

`uv pip install "C:\Users\BhaveshPadharia\Bhavesh\Cortexa\cortexa-sdk\dist\cortexa_sdk-0.1.0-py3-none-any.whl"`

```python
import os
from cortexa_sdk import CortexaClient

with CortexaClient(api_key=os.getenv("CORTEXA_API_KEY", "your_api_key")) as client:
    response = client.interactions.create(
        query="What is Machine Learning",
        entrypoint="invoke_prism"
    )
    print(response.response)

```

---

## Table of Contents

1. Features
2. Installation
3. Usage Guide
4. Live WebSocket API
5. Error Handling
6. Running Tests

---

## Features

* **Synchronous & Asynchronous Clients**: `CortexaClient` and `AsyncCortexaClient` support both standard blocking code and async context management.
* **Dual Entrypoints**: Support for both standard invoke (`invoke`) and advanced Prism reasoning paths (`invoke_prism`) mapped to core endpoints.
* **Typed Models (Pydantic)**: Full validation and autocomplete support for requests, responses, and session metadata.
* **Automatic Retries**: Exponential backoff and retry handling for transient errors (429, 5xx, timeouts).
* **Health Check Resource (`ping`)**: Lightweight connectivity verification without processing pipeline tokens.
* **Live WebSockets**: Persistent bidirectional streaming via `/api/core/live` and `/api/core/live-prism`.

---

## Installation

Add the SDK to your project using `uv`:

```bash
uv add cortexa-sdk

```

---

## Usage Guide

### Synchronous Client

```python
from cortexa_sdk import CortexaClient

with CortexaClient(api_key="your_api_key") as client:
    # Check core health
    ping = client.ping.ping()
    print(f"Status: {ping.status}")

    # Create an interaction via Prism entrypoint
    response = client.interactions.create(
        query="What is Machine Learning?",
        entrypoint="invoke_prism",
    )

    print(response.query)
    print(response.response)

```

### Asynchronous Client

```python
import asyncio
from cortexa_sdk import AsyncCortexaClient

async def main():
    async with AsyncCortexaClient(api_key="your_api_key") as client:
        response = await client.interactions.create(
            query="What is Machine Learning?",
            entrypoint="invoke",
        )
        print(response.response)

asyncio.run(main())

```

---

## Live WebSocket API

Connect over persistent WebSockets for real-time text streaming using `AsyncCortexaClient`:

```python
import asyncio
from cortexa_sdk import AsyncCortexaClient, LiveConnectConfig

async def main():
    async with AsyncCortexaClient(api_key="your_api_key") as client:
        config = LiveConnectConfig(
            response_modalities=["TEXT"],
            system_instruction="You are a helpful real-time assistant.",
        )

        async with client.live.connect(config=config) as session:
            async def receive_worker():
                async for response in session.receive():
                    if response.text:
                        print(response.text, end="", flush=True)
                    if response.server_content and response.server_content.turn_complete:
                        print("\n--- Turn Complete ---")
                        break

            receive_task = asyncio.create_task(receive_worker())
            await session.send(
                input="Why must dark controls be placed alongside authentic samples in ICH Q1B?",
                end_of_turn=True,
            )
            await receive_task

asyncio.run(main())

```

---

## Error Handling

The SDK provides explicit exceptions inheriting from `CortexaError`:

```python
from cortexa_sdk import (
    CortexaClient,
    AuthenticationError,
    BadRequestError,
    APIConnectionError,
    RateLimitError,
)

with CortexaClient(api_key="your_api_key") as client:
    try:
        response = client.interactions.create(query="Hello")
    except AuthenticationError:
        print("Invalid or missing API key.")
    except BadRequestError as e:
        print(f"Bad request: {e.response_body}")
    except APIConnectionError:
        print("Could not connect to Cortexa Core server.")

```

---

## Running Tests

### Unit & Mocked Tests

Run unit tests via `pytest` (uses `respx` mocks by default without needing a running server):

```bash
uv run pytest tests/ -v

```

### Live Integration Tests

To run live smoke tests against a running Cortexa Core instance, set `CORTEXA_RUN_LIVE_TESTS=1` and optionally configure the base URL via `CORTEXA_CORE_BASE_URL` or `CORTEXA_CORE_URL`:

```bash
# Windows Command Prompt
set CORTEXA_RUN_LIVE_TESTS=1
set CORTEXA_CORE_BASE_URL=http://127.0.0.1:8000
uv run pytest tests/test_live.py -v -s

# Linux / macOS / PowerShell
CORTEXA_RUN_LIVE_TESTS=1 CORTEXA_CORE_BASE_URL=http://127.0.0.1:8000 uv run pytest tests/test_live.py -v -s

```
