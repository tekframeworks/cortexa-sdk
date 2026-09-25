# Cortexa Python SDK

Python SDK for the **Cortexa Core** reasoning API.

The SDK provides a simple client interface for interacting with Cortexa Core, including:

- Synchronous API requests
- Asynchronous API requests
- Multiple Cortexa Core entrypoints
- Application authentication using App ID and Client Secret
- Typed request and response models
- Automatic retries for transient failures
- Explicit exception handling
- Bidirectional live WebSocket communication

---

## Table of Contents

1. [Features](#features)
2. [Requirements](#requirements)
3. [Installation](#installation)
4. [Authentication](#authentication)
5. [Usage Guide](#usage-guide)
   - [Synchronous Client](#synchronous-client)
   - [Asynchronous Client](#asynchronous-client)
6. [Live WebSocket API](#live-websocket-api)
7. [Error Handling](#error-handling)
8. [Running Tests](#running-tests)
9. [Project Structure](#project-structure)

---

## Features

### Synchronous and Asynchronous Clients

The SDK provides both synchronous and asynchronous clients:

- `CortexaEnterpriseClient`
- `AsyncCortexaEnterpriseClient`

This allows the SDK to be used in both traditional Python applications and asynchronous applications.

### Multiple Entrypoints

The SDK supports Cortexa Core entrypoints such as:

- `event`
- `prism-event`

Example:

```python
response = client.interactions.create(
    query="What is Machine Learning?",
    entrypoint="event",
)
````

For Prism-based processing:

```python
response = client.interactions.create(
    query="What is Machine Learning?",
    entrypoint="prism-event",
)
```

### Typed Models

The SDK uses typed models for requests, responses, configuration, and WebSocket messages.

This provides:

* Request validation
* Response validation
* IDE autocomplete
* Better type safety
* Easier integration with Python applications

### Automatic Retries

The SDK automatically retries transient failures such as:

* HTTP `4xx`
* HTTP `5xx`
* Connection failures
* Request timeouts

Retries use exponential backoff to avoid repeatedly sending requests to an unavailable service.

### Live WebSockets

The SDK supports persistent bidirectional WebSocket communication for real-time interactions.

The WebSocket API supports:

* Persistent connections
* Sending user input
* Turn completion events
* Real-time text output

---

## Requirements

* Python `3.12+`
* `uv`
* Access to a running Cortexa Core API
* Valid Cortexa application credentials:

  * App ID
  * Client Secret

---

## Installation

### Install a Local Wheel

If you have received a local SDK wheel file:

```bash
uv pip install "path/cortexa_enterprise_sdk-0.1.0-py3-none-any.whl"
```

---

# Authentication

Cortexa SDK uses application credentials to authenticate requests.

The required credentials are:

```text
CORTEXA_APP_ID
CORTEXA_CLIENT_SECRET
```

It is recommended to store these values in environment variables instead of hard-coding them in source code.

### `.env`

```env
CORTEXA_APP_ID=your_app_id
CORTEXA_CLIENT_SECRET=your_client_secret
```

Load the environment variables using `python-dotenv`:

```bash
uv add python-dotenv
```

Then:

```python
import os

from dotenv import load_dotenv

load_dotenv()

app_id = os.getenv("CORTEXA_APP_ID")
client_secret = os.getenv("CORTEXA_CLIENT_SECRET")
```

> **Security Note:** Never commit App IDs, Client Secrets, API keys, or other credentials to source control.

---

# Usage Guide

## Synchronous Client

The synchronous client is useful for standard Python applications and scripts.

### Example

```python
import os

from dotenv import load_dotenv

from cortexa_enterprise_sdk import CortexaEnterpriseClient

load_dotenv()

CORTEXA_APP_ID = os.getenv("CORTEXA_APP_ID")
CORTEXA_CLIENT_SECRET = os.getenv("CORTEXA_CLIENT_SECRET")

QUERY_TEXT = (
    "According to the ICH Q1B photostability document in our knowledge base, "
    "why must dark controls (protected samples) be placed alongside the "
    "authentic sample during light exposure?"
)

with CortexaEnterpriseClient(
    app_id=CORTEXA_APP_ID,
    client_secret=CORTEXA_CLIENT_SECRET,
) as client:

    response = client.interactions.create(
        query=QUERY_TEXT,
        entrypoint="event",
    )

    print(response)
```

### Using the Prism Entrypoint

To use the Prism processing path:

```python
response = client.interactions.create(
    query=QUERY_TEXT,
    entrypoint="prism-event",
)

print(response)
```

---

# Asynchronous Client

The asynchronous client can be used with Python's `asyncio` framework.

### Example

```python
import asyncio

from cortexa_enterprise_sdk import AsyncCortexaEnterpriseClient


async def main() -> None:
    async with AsyncCortexaEnterpriseClient(
        app_id="your_app_id",
        client_secret="your_client_secret",
    ) as client:

        response = await client.interactions.create(
            query="What is Machine Learning?",
            entrypoint="event",
        )

        print(response.response)


if __name__ == "__main__":
    asyncio.run(main())
```

---

# Live WebSocket API

The Cortexa SDK provides a live WebSocket API for real-time text streaming.

Use `AsyncCortexaEnterpriseClient` with the `live` interface.

## WebSocket Example

```python
import asyncio

from cortexa_enterprise_sdk import (
    AsyncCortexaEnterpriseClient,
    LiveConnectConfig,
)


async def main() -> None:
    async with AsyncCortexaEnterpriseClient(
        app_id="your_app_id",
        client_secret="your_client_secret",
    ) as client:

        config = LiveConnectConfig(
            response_modalities=["TEXT"],
            system_instruction=(
                "You are a helpful real-time assistant."
            ),
        )

        async with client.live.connect(
            config=config,
        ) as session:

            async def receive_worker() -> None:
                async for response in session.receive():

                    if response.text:
                        print(
                            response.text,
                            end="",
                            flush=True,
                        )

                    if (
                        response.server_content
                        and response.server_content.turn_complete
                    ):
                        print("\n--- Turn Complete ---")
                        break

            receive_task = asyncio.create_task(
                receive_worker()
            )

            await session.send(
                input=(
                    "Why must dark controls be placed alongside "
                    "authentic samples in ICH Q1B?"
                ),
                end_of_turn=True,
            )

            await receive_task


if __name__ == "__main__":
    asyncio.run(main())
```

---


# Error Handling

The SDK provides explicit exception classes derived from `CortexaError`.

Common exceptions include:

* `AuthenticationError`
* `BadRequestError`
* `APIConnectionError`
* `RateLimitError`

### Example

```python
from cortexa_enterprise_sdk import (
    CortexaEnterpriseClient,
    AuthenticationError,
    BadRequestError,
    APIConnectionError,
    RateLimitError,
)


with CortexaEnterpriseClient(
    app_id="your_app_id",
    client_secret="your_client_secret",
) as client:

    try:
        response = client.interactions.create(
            query="Hello",
            entrypoint="event",
        )

        print(response)

    except AuthenticationError:
        print(
            "Invalid or missing App ID / Client Secret."
        )

    except BadRequestError as exc:
        print(
            f"Bad request: {exc.response_body}"
        )

    except RateLimitError:
        print(
            "Rate limit exceeded. Please try again later."
        )

    except APIConnectionError:
        print(
            "Could not connect to the Cortexa Core server."
        )
```

---

# Running Tests

The SDK provides unit tests, mocked integration tests, and optional live integration tests.

## Unit and Mocked Tests

Run the complete test suite:

```bash
uv run pytest tests/ -v
```

The mocked tests do not require a running Cortexa Core server.

---

## Live Integration Tests

Live integration tests require a running Cortexa Core instance.

Set the following environment variables:

```text
CORTEXA_RUN_LIVE_TESTS=1
CORTEXA_CORE_BASE_URL=http://127.0.0.1:8000
```

### Windows Command Prompt

```cmd
set CORTEXA_RUN_LIVE_TESTS=1
set CORTEXA_CORE_BASE_URL=http://127.0.0.1:8000

uv run pytest tests/test_live.py -v -s
```

### Linux / macOS

```bash
export CORTEXA_RUN_LIVE_TESTS=1
export CORTEXA_CORE_BASE_URL=http://127.0.0.1:8000

uv run pytest tests/test_live.py -v -s
```

---

# Project Structure

A typical Cortexa SDK project structure is:

```text
cortexa-sdk/
│
├── cortexa_enterprise_sdk/
│   ├── __init__.py
│   ├── client.py
│   ├── async_client.py
│   ├── interactions.py
│   ├── exceptions.py
│   ├── models/
│   └── live/
│
├── tests/
│   ├── test_client.py
│   ├── test_interactions.py
│   ├── test_live.py
│   └── ...
│
├── pyproject.toml
├── README.md
└── uv.lock
```

---

# Environment Variables

The following environment variables can be used to configure the SDK and integration tests:

| Variable                 | Description                       | Required            |
| ------------------------ | --------------------------------- | ------------------- |
| `CORTEXA_APP_ID`         | Cortexa application ID            | Yes                 |
| `CORTEXA_CLIENT_SECRET`  | Cortexa application client secret | Yes                 |
| `CORTEXA_RUN_LIVE_TESTS` | Enables live integration tests    | Only for live tests |
| `CORTEXA_CORE_BASE_URL`  | Cortexa Core API base URL         | Only for live tests |

Example:

```env
CORTEXA_APP_ID=your_app_id
CORTEXA_CLIENT_SECRET=your_client_secret
CORTEXA_CORE_BASE_URL=http://127.0.0.1:8000
CORTEXA_RUN_LIVE_TESTS=1
```

---

# Troubleshooting

## Authentication Error

If you receive an authentication error, verify that:

1. `CORTEXA_APP_ID` is configured.
2. `CORTEXA_CLIENT_SECRET` is configured.
3. The credentials are valid.
4. The Cortexa Core authentication configuration is available.

Check the environment variables:

```python
import os

print(os.getenv("CORTEXA_APP_ID"))
print(os.getenv("CORTEXA_CLIENT_SECRET"))
```

> Avoid printing secrets in production logs.

---

## Connection Error

If the SDK cannot connect to Cortexa Core, verify that the Core service is running and that the configured URL is correct.

For local development:

```text
http://127.0.0.1:8000
```

---

## Live WebSocket Connection Error

For WebSocket integration testing, verify:

* Cortexa Core is running.
* The WebSocket endpoint is enabled.
* Application credentials are valid.
* The configured Core URL is correct.
* The WebSocket route is available.

---

# Development

Install development dependencies:

```bash
uv sync
```

Run the test suite:

```bash
uv run pytest tests/ -v
```

Run tests with output:

```bash
uv run pytest tests/ -v -s
```