# Cortexa Python SDK

Python SDK for the **Cortexa Core** reasoning API. It gives you a
Gemini-style client (`client.interactions.create(...)`) on top of Cortexa's
`/api/core/invoke` endpoint, with typed responses, sync + async
support, automatic retries, and clean error handling.

Install with `uv add cortexa-sdk`, then import the SDK using the valid
Python identifier `cortexa_sdk`:

```python
from cortexa_sdk import CortexaClient

with CortexaClient(api_key="your_api_key") as client:
    response = client.interactions.create(query="What is Machine Learning")
    print(response.response)
```

**That's it.** No URLs, no endpoint paths, no server config — the user
provides only their `api_key`. The SDK handles connecting to Cortexa Core
internally.

---

## Table of Contents

1. [What This SDK Does](#what-this-sdk-does)
2. [How It Maps to Cortexa's Architecture](#how-it-maps-to-cortexas-architecture)
3. [Project File Structure](#project-file-structure)
4. [Installing the SDK (as a user)](#installing-the-sdk-as-a-user)
5. [Usage Guide](#usage-guide)
6. [WebSocket Live API](#websocket-live-api)
7. [Error Handling](#error-handling)
8. [Building the SDK From Source (as a developer)](#building-the-sdk-from-source-as-a-developer)
9. [Running Tests](#running-tests)
10. [Publishing to PyPI](#publishing-to-pypi)
11. [Extending the SDK](#extending-the-sdk)
12. [Roadmap](#roadmap)

---

## What This SDK Does

Cortexa Core runs a multi-step LangGraph pipeline (safety gating, intent
classification, routing, optional retrieval/reasoning, and a final LLM
composition step) behind a single HTTP endpoint:

```
POST /api/core/invoke
```

Calling that endpoint directly means dealing with raw JSON, manual retries,
and no autocomplete. This SDK wraps it so you get:

- **Typed request/response models** (Pydantic) instead of raw dicts
- **Sync and async clients** (`CortexaClient` / `AsyncCortexaClient`)
- **Automatic retries** with backoff on transient failures (429, 5xx, timeouts)
- **Clear exceptions** (`AuthenticationError`, `RateLimitError`, etc.) instead
  of manually checking status codes
- **Health check endpoint** (ping) to verify connection without processing a query
- **Gemini-style live WebSocket sessions** for bidirectional text streaming

---

## How It Maps to Cortexa's Architecture

Cortexa Core's internal LangGraph pipeline looks like this:

```
FastAPI -> Prepare -> DecisionGate -> Intent Classifier
                                   -> Router -> Planner (if reasoning)
                                             -> Collector -> Qdrant (if RAG)
                                                          -> Challenger
                    -> Join Composer -> Communicator -> Composer -> Finalize
```

The current `/api/core/invoke` endpoint returns a clean, simple response:

| JSON field | Description                |
|------------|----------------------------|
| `query`    | The user's input question  |
| `response` | The final answer from core |

**Design Philosophy:** The SDK exposes only the essential response fields to keep the API simple. The core handles all internal pipeline complexity (DecisionGate, Intent Classification, Router, Planner, Collector, Challenger, Communicator, Composer) internally and returns a single, clean final response.

---

## Project File Structure

```
cortexa-sdk/
├── pyproject.toml              # Package metadata and build config
├── README.md                   # Project documentation
├── uv.lock                     # Locked dependency graph for uv
├── .gitignore
├── main.py                     # Simple local entry point
├── examples/
│   └── quick_start.py          # Sync/async usage examples
├── src/
│   └── cortexa_sdk/
│       ├── __init__.py         # Public exports: CortexaClient, AsyncCortexaClient, etc.
│       ├── _base_client.py     # Shared HTTP transport, retries, auth, exceptions
│       ├── _client.py          # Public client classes
│       ├── _exceptions.py      # SDK exception hierarchy
│       ├── _live.py            # WebSocket live session support
│       ├── _version.py         # Package version
│       ├── resources/
│       │   ├── __init__.py     # Resource exports
│       │   ├── ping.py         # Ping health-check resource
│       │   └── response.py     # Interaction query resource
│       └── types/
│           ├── __init__.py     # Public type exports
│           ├── live.py         # Live session config and message models
│           ├── ping.py         # PingResponse model
│           ├── request.py      # PrismRequest / SessionMetadata models
│           └── response.py     # PrismResponse model
├── tests/
│   ├── __init__.py
│   ├── conftest.py             # Shared pytest fixtures
│   ├── test_client.py          # HTTP client unit tests
│   ├── test_live.py            # Live integration smoke test
│   ├── test_live_debug.py      # Debugging/inspection live test
│   ├── test_live_ws.py         # Live WebSocket integration test
│   └── test_ping.py            # Ping feature tests
└── dist/                       # Built package artifacts (generated)
```

---

## Installing the SDK (as a user)

Once published to PyPI:

```bash
uv add cortexa-sdk
```

For local development against a version you haven't published yet:

```bash
git clone https://github.com/yourorg/cortexa-sdk.git
cd cortexa-sdk
# Use `uv init` only when starting a new project without a pyproject.toml.
uv venv
```

---

## Usage Guide

### Synchronous client

```python
from cortexa_sdk import CortexaClient

with CortexaClient(api_key="your_api_key") as client:
    # Check health of Cortexa Core
    ping = client.ping.ping()
    print(f"Status: {ping.status}")

    # Send a query
    response = client.interactions.create(
        query="What is Machine Learning",
    )

    print(response.query)  # Input question
    print(response.response)  # Final answer
```

### Asynchronous client

```python
import asyncio
from cortexa_sdk import AsyncCortexaClient


async def main():
    async with AsyncCortexaClient(api_key="your_api_key") as client:
        # Check health
        ping = await client.ping.ping()
        print(f"Status: {ping.status}")

        # Send query
        response = await client.interactions.create(query="What is Machine Learning")
        print(response.response)


asyncio.run(main())
```

### Ping / Health Check

Before running complex queries, verify your connection to Cortexa Core:

```python
from cortexa_sdk import CortexaClient
from cortexa_sdk._exceptions import (
    APIConnectionError,
    AuthenticationError,
)

with CortexaClient(api_key="your_api_key") as client:
    try:
        # Quick health check -- no query processing, no token cost
        ping = client.ping.ping()
        print(f"✓ Connected: {ping.status}")
    except AuthenticationError:
        print("✗ Invalid API key")
    except APIConnectionError:
        print("✗ Cannot reach Cortexa Core -- check CORTEXA_CORE_BASE_URL")
    
    # Now safe to run queries
    response = client.interactions.create(query="Your question")
```

The ping endpoint:
- Verifies network connectivity to `CORTEXA_CORE_BASE_URL`
- Validates your API key (authentication check)
- Confirms the core is responsive
- Returns quickly (no pipeline processing, no token cost)

### WebSocket live API

The asynchronous client provides a Gemini-style live API over a persistent
WebSocket connection. The SDK derives the WebSocket URL automatically from
`CORTEXA_CORE_BASE_URL`:

```text
http://127.0.0.1:8000/ -> ws://127.0.0.1:8000/api/core/ws
https://api.cortexa.ai/ -> wss://api.cortexa.ai/api/core/ws
```

Example:

```python
import asyncio

from cortexa_sdk import AsyncCortexaClient, LiveConnectConfig


async def main():
    async with AsyncCortexaClient(api_key="your_api_key") as client:
        config = LiveConnectConfig(
            response_modalities=["TEXT"],
            system_instruction="You are a helpful real-time assistant.",
        )

        async with client.live.connect(
            config=config,
        ) as session:

            async def receive_messages():
                async for response in session.receive():
                    if response.text:
                        print(response.text, end="", flush=True)
                    if (
                        response.server_content
                        and response.server_content.turn_complete
                    ):
                        print("\n--- Turn Complete ---")

            receive_task = asyncio.create_task(receive_messages())
            await session.send(
                input="Explain why dark controls are required in ICH Q1B "
                "photostability testing.",
                end_of_turn=True,
            )

            await asyncio.sleep(5)
            receive_task.cancel()
            await asyncio.gather(receive_task, return_exceptions=True)


asyncio.run(main())
```

`session.send()` and `session.receive()` operate on the same persistent
connection. Streamed text is available through `response.text`. The server
marks a completed turn with
`response.server_content.turn_complete == True`.

The Core application must expose a WebSocket route at `/ws` in its active
FastAPI entrypoint. With the default `/api/core` deployment prefix, the full
client endpoint is `/api/core/ws`.

### Configuring timeouts and retries

The public constructor only accepts `api_key`, `timeout`, and `max_retries`
-- no server address:

```python
with CortexaClient(
    api_key="your_api_key",
    timeout=30.0,  # seconds per request
    max_retries=3,  # retries on connection errors / 429 / 5xx
) as client:
    ...
```

### Hiding the server address (`base_url`)

By design, **there is no `base_url` argument on `CortexaClient` or
`AsyncCortexaClient`.** The Cortexa Core server address lives in exactly one
place -- `CORTEXA_CORE_BASE_URL` in `src/cortexa/_base_client.py`:

```python
CORTEXA_CORE_BASE_URL = "http://127.0.0.1:8000"
```

This is intentional: a user should only ever need an `api_key` to get a
response, exactly like this:

```python
from cortexa_sdk import CortexaClient

with CortexaClient(api_key="your_api_key") as client:
    response = client.interactions.create(query="What is Machine Learning")
    print(response.response)
```

**Before deploying Cortexa Core to production**, update that single
constant (e.g. to `"https://api.cortexa.ai"`). Every user who upgrades the
SDK picks up the new address automatically -- no changes to their code, and
no way for them to accidentally point the SDK at the wrong server.

If you ever need a per-environment override (e.g. staging vs. production)
for **internal testing only**, `BaseClient`/`AsyncBaseClient` accept a
private `_base_url_override` argument that is *not* exposed on the public
`CortexaClient`/`AsyncCortexaClient` classes -- this is what the test suite uses to
point at a mocked server. It should never be documented or given to SDK
end users.

### Where does `api_key` come from?

The Cortexa Enterprise system issues API keys per user/organization. The
key is sent as `Authorization: Bearer <api_key>` on every request, and your
FastAPI server validates it against its own database before running the
LangGraph pipeline. During local development, if your server doesn't yet
enforce authentication, any string works as a placeholder.

---

## Error Handling

All errors inherit from `CortexaError`, so you can catch broadly or
specifically:

```python
from cortexa_sdk import (
    CortexaClient,
    AuthenticationError,
    RateLimitError,
    BadRequestError,
    APIConnectionError,
    CortexaError,
)

with CortexaClient(api_key="your_api_key") as client:
    try:
        interaction = client.interactions.create(query="Hello")
    except AuthenticationError:
        print("Invalid API key -- check your credentials")
    except RateLimitError:
        print("Too many requests -- slow down")
    except BadRequestError as e:
        print(f"Invalid request: {e.response_body}")
    except APIConnectionError:
        print("Could not reach the Cortexa server -- check base_url / network")
    except CortexaError as e:
        print(f"Unexpected error: {e}")
```
---

## Building the SDK From Source (as a developer)

### 1. Set up a virtual environment

```bash
# Run `uv init` first only when creating a new project.
uv venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
```

### 2. Install in editable mode with dev dependencies

```bash
uv sync --extra dev
```

This installs `httpx`, `pydantic`, plus `pytest`, `pytest-asyncio`, `respx`,
`build`, and `twine` for testing and packaging.

### 3. Verify the install

```python
uv run python -c "from cortexa_sdk import CortexaClient; print('OK')"
```

---

## Running Tests

Before committing changes to git, run:

```bash
uv run ruff check && uv run ruff format --check
```

This ensures the code passes Ruff linting and formatting checks before you commit.

Run the normal pytest suite:

```bash
uv run pytest tests/ -v
```

The default suite passes without a live Cortexa server because the HTTP tests use
`respx` mocks. Any live integration checks are skipped unless you opt in explicitly.

With coverage:

```bash
uv add --dev pytest-cov
uv run pytest --cov=cortexa tests/
```

To run the live integration tests against a real local Cortexa Core deployment,
set the environment flag before invoking pytest:

```bash
CORTEXA_RUN_LIVE_TESTS=1 uv run pytest tests/ -v
```

This enables the live smoke tests for:

- `tests/test_live.py`
- `tests/test_live_debug.py`
- `tests/test_live_ws.py`

To run the skipped mocked HTTP tests explicitly with the live env flag enabled, use:

```bash
CORTEXA_RUN_LIVE_TESTS=1 uv run pytest tests/test_client.py -s -v
```

If you want to run only the live WebSocket test file, use:

```bash
CORTEXA_RUN_LIVE_TESTS=1 uv run pytest tests/test_live_ws.py -v
```

These tests connect to a real server at `http://127.0.0.1:8000` and are intended
for manual validation of the live API and WebSocket behavior.

---

## Publishing to PyPI

### 1. Bump the version

Update `version` in both `pyproject.toml` and `src/cortexa/_version.py`.

### 2. Build the package

```bash
uv add --dev build
uv build
```

This creates `dist/cortexa_sdk-0.1.0-py3-none-any.whl` and a `.tar.gz`.

To install the locally built wheel into another uv project:

```bash
uv add ./dist/cortexa_sdk-0.1.0-py3-none-any.whl
```

Now anyone can run `uv add cortexa-sdk`.

---

---

