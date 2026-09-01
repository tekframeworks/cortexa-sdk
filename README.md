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
2. [Features](#features)
3. [How It Maps to Cortexa's Architecture](#how-it-maps-to-cortexas-architecture)
4. [Project File Structure](#project-file-structure)
5. [Installing the SDK (as a user)](#installing-the-sdk-as-a-user)
6. [Usage Guide](#usage-guide)
7. [API Reference](#api-reference)
8. [WebSocket Live API (Detailed)](#websocket-live-api-detailed)
9. [Error Handling](#error-handling)
10. [Common Use Cases and Examples](#common-use-cases-and-examples)
11. [Advanced Features](#advanced-features)
12. [Troubleshooting](#troubleshooting)
13. [FAQ](#faq)
14. [Building the SDK From Source (as a developer)](#building-the-sdk-from-source-as-a-developer)
15. [Running Tests](#running-tests)
16. [Publishing to PyPI](#publishing-to-pypi)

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

## Features

### 1. Synchronous and Asynchronous Clients

The SDK provides both synchronous and asynchronous clients for different use cases:

- **`CortexaClient`**: Synchronous client using context manager (`with` statement)
- **`AsyncCortexaClient`**: Asynchronous client using async context manager (`async with`)

Both expose the same API and methods, making it easy to switch between sync and async code.

### 2. Typed Request/Response Models

All requests and responses are validated using **Pydantic** models:

- **Request Models**:
  - `PrismRequest`: Main request model with `query` (str) and optional `session_metadata`
  - `SessionMetadata`: Optional metadata containing `session_id`, `user_id`, and `trace_id`

- **Response Models**:
  - `PrismResponse`: Clean response model with `query` and `response` fields
  - `PingResponse`: Health check response with `status` and optional `message`
  - `LiveServerResponse`: WebSocket message response with `type`, `server_content`, and raw data

Benefits:
- IDE autocomplete and type hints for request building
- Automatic validation before sending requests over the network
- Clear error messages for invalid input
- Strongly-typed responses with no guessing

### 3. Automatic Retries with Exponential Backoff

Transient failures are handled automatically:

- **Retryable Status Codes**: 429 (rate limit), 500, 502, 503, 504 (server errors)
- **Retryable Connection Errors**: Network timeouts, connection refused, DNS failures
- **Backoff Strategy**: Exponential backoff (2^attempt seconds)
- **Configurable**: Set `max_retries` when creating the client (default: 2)

```python
# Custom retry configuration
with CortexaClient(
    api_key="your_api_key",
    max_retries=5  # Retry up to 5 times
) as client:
    response = client.interactions.create(query="Your question")
```

### 4. Health Check Endpoint (Ping)

Lightweight verification of connection to Cortexa Core without processing a query:

- Verifies network connectivity
- Validates API key (authentication check)
- Confirms server responsiveness
- Returns quickly with no token cost
- Useful for application startup checks

```python
ping = client.ping.ping()
# Returns PingResponse with status="connected" and optional message
```

### 5. Main Query Interface (Interactions)

Send queries to Cortexa Core and receive responses:

- **Method**: `client.interactions.create(query=...)`
- **Parameters**:
  - `query` (str, required): The user's question or instruction
  - `session_id` (str, optional): Groups multiple requests into a conversation
  - `user_id` (str, optional): Identifies the end-user making the request
  - `trace_id` (str, optional): For distributed tracing across services

```python
response = client.interactions.create(
    query="What is Machine Learning?",
    session_id="conv-123",
    user_id="user-456",
    trace_id="trace-789"
)
print(response.query)      # Input question
print(response.response)   # Final answer from core
```

### 6. Gemini-style Live WebSocket API

Bidirectional streaming over persistent WebSocket connections:

- Real-time text streaming
- Turn-based conversation support
- Configurable system instructions
- Custom response modalities
- Session state preservation
- Automatic URL derivation from base URL

```python
async with client.live.connect(config=config) as session:
    async def receive_messages():
        async for response in session.receive():
            if response.text:
                print(response.text, end="", flush=True)
    
    receive_task = asyncio.create_task(receive_messages())
    await session.send(input="Your message", end_of_turn=True)
```

### 7. Session Metadata Support

Track and correlate requests across sessions:

- **`session_id`**: Group multiple queries into one conversation/session
- **`user_id`**: Identify which end-user is making requests
- **`trace_id`**: Enable distributed tracing and debugging across services

```python
# All three requests are tied together
response1 = client.interactions.create(
    query="What is ML?",
    session_id="conversation-1",
    user_id="alice",
    trace_id="trace-abc123"
)

response2 = client.interactions.create(
    query="Tell me more",
    session_id="conversation-1",  # Same session
    user_id="alice",              # Same user
    trace_id="trace-abc124"       # Incrementing trace
)
```

### 8. Configurable Timeouts and Retries

Fine-tune client behavior:

- **`timeout`**: Per-request timeout in seconds (default: 60s)
- **`max_retries`**: Number of automatic retries (default: 2)

```python
with CortexaClient(
    api_key="your_api_key",
    timeout=120.0,    # 2 minutes per request
    max_retries=3     # Retry 3 times on failure
) as client:
    response = client.interactions.create(query="Complex question")
```

### 10. Hidden Complexity with Clean API

The SDK hides Cortexa Core's internal pipeline complexity:

- Users only provide `api_key`, `query`, and optional metadata
- No need to understand or interact with internal nodes:
  - DecisionGate, Intent Classification, Router
  - Planner, Collector, Challenger
  - Communicator, Composer, Finalize
- Clean, simple response with just `query` and `response` fields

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

## API Reference

### Client Classes

#### `CortexaClient` (Synchronous)

Synchronous client for communicating with Cortexa Core.

**Constructor Parameters:**
- `api_key` (str, required): Your Cortexa API key
- `timeout` (float, optional): Per-request timeout in seconds (default: 60.0)
- `max_retries` (int, optional): Number of automatic retries (default: 2)

**Attributes:**
- `ping`: PingResource instance for health checks
- `interactions`: ResponseResource instance for queries
- `live`: LiveManager instance for WebSocket sessions

**Example:**
```python
with CortexaClient(api_key="sk-...") as client:
    response = client.interactions.create(query="What is ML?")
```

#### `AsyncCortexaClient` (Asynchronous)

Asynchronous client for communicating with Cortexa Core.

**Constructor Parameters:**
- Same as `CortexaClient`

**Attributes:**
- Same as `CortexaClient`, but all methods are async

**Example:**
```python
async with AsyncCortexaClient(api_key="sk-...") as client:
    response = await client.interactions.create(query="What is ML?")
```

### Resource Methods

#### `client.ping.ping()` / `await client.ping.ping()`

Verify connection to Cortexa Core.

**Parameters:** None

**Returns:** `PingResponse`
- `status` (str): Connection status (typically "connected")
- `message` (str, optional): Additional status message

**Raises:**
- `APIConnectionError`: Cannot reach the server
- `AuthenticationError`: Invalid API key
- `APIStatusError`: Other HTTP errors

**Example:**
```python
ping = client.ping.ping()
print(f"Status: {ping.status}")  # "connected"
```

#### `client.interactions.create()` / `await client.interactions.create()`

Send a query to Cortexa Core and receive a response.

**Parameters:**
- `query` (str, required): The user's question or instruction
- `session_id` (str, optional): Groups requests into a session
- `user_id` (str, optional): Identifies the end-user
- `trace_id` (str, optional): For distributed tracing

**Returns:** `PrismResponse`
- `query` (str): The input question
- `response` (str): The final answer from Cortexa Core

**Raises:**
- `APIConnectionError`: Cannot reach the server
- `AuthenticationError`: Invalid API key
- `RateLimitError`: Too many requests
- `BadRequestError`: Invalid request payload
- `APIStatusError`: Other HTTP errors

**Example:**
```python
response = client.interactions.create(
    query="What is Machine Learning?",
    session_id="sess-123",
    user_id="user-456"
)
print(response.response)  # "Machine learning is..."
```

#### `client.live.connect()` / `await client.live.connect()`

Establish a persistent WebSocket connection for bidirectional streaming.

**Parameters:**
- `config` (LiveConnectConfig, optional): Live session configuration
  - `response_modalities` (list[str], optional): Response types, e.g. `["TEXT"]`
  - `system_instruction` (str, optional): Custom system prompt

**Returns:** `LiveContextManager` (async context manager)

**Example:**
```python
config = LiveConnectConfig(
    response_modalities=["TEXT"],
    system_instruction="You are helpful."
)

async with client.live.connect(config=config) as session:
    async def receive_messages():
        async for response in session.receive():
            if response.text:
                print(response.text, end="", flush=True)
    
    receive_task = asyncio.create_task(receive_messages())
    await session.send(input="Your message", end_of_turn=True)
    await asyncio.sleep(5)
    receive_task.cancel()
```

### Live Session Methods

#### `session.send()` / `await session.send()`

Send text input over the WebSocket connection.

**Parameters:**
- `input` (str, optional): Text to send (or use `text=` keyword)
- `text` (str, optional): Alternative to `input`
- `end_of_turn` (bool, optional): Mark end of user's turn (default: True)
- `metadata` (dict, optional): Custom metadata for the request

**Example:**
```python
await session.send(input="Explain quantum computing", end_of_turn=True)
```

#### `session.receive()` / `await session.receive()`

Receive streamed responses from the server.

**Returns:** AsyncIterator[LiveServerResponse]
- `type` (str): Message type ("server_content", "system", "error")
- `server_content` (LiveServerContent): The actual content
  - `text` (str, optional): Streamed text response
  - `node` (str, optional): Pipeline node name (e.g., "Composer")
  - `status` (str, optional): Status message
  - `turn_complete` (bool): Whether the turn is complete
- `raw_data` (dict, optional): Raw JSON data

**Example:**
```python
async for response in session.receive():
    if response.text:
        print(response.text, end="", flush=True)
    if response.server_content.turn_complete:
        print("\n--- Turn Complete ---")
```

### Data Models

#### `PrismResponse`

Response from `client.interactions.create()`.

**Fields:**
- `query` (str): The input question
- `response` (str): The final answer

#### `PrismRequest`

Internal request model (used automatically by the SDK).

**Fields:**
- `query` (str): The user's question
- `session_metadata` (SessionMetadata, optional): Metadata about the session

#### `SessionMetadata`

Optional metadata for tracking requests.

**Fields:**
- `session_id` (str, optional): Session identifier
- `user_id` (str, optional): User identifier
- `trace_id` (str, optional): Trace identifier

#### `PingResponse`

Response from `client.ping.ping()`.

**Fields:**
- `status` (str): Connection status
- `message` (str, optional): Status message

#### `LiveConnectConfig`

Configuration for WebSocket sessions.

**Fields:**
- `response_modalities` (list[str]): Requested response types (default: `["TEXT"]`)
- `system_instruction` (str, optional): System prompt for the session

#### `LiveServerResponse`

Message received via WebSocket.

**Fields:**
- `type` (str): Message type
- `server_content` (LiveServerContent, optional): Content from server
- `text` (str, property): Convenience property to access `server_content.text`

#### `LiveServerContent`

The actual content in a WebSocket message.

**Fields:**
- `text` (str, optional): Streamed text content
- `node` (str, optional): Pipeline node name
- `status` (str, optional): Status information
- `turn_complete` (bool): Whether the turn is complete

### Exception Classes

All exceptions inherit from `CortexaError`:

- **`CortexaError`**: Base exception for all SDK errors
- **`APIConnectionError`**: Network/connectivity issues (no server response)
- **`APIStatusError`**: Base class for HTTP status errors
  - **`AuthenticationError`** (HTTP 401): Invalid or missing API key
  - **`PermissionDeniedError`** (HTTP 403): API key lacks permission
  - **`NotFoundError`** (HTTP 404): Resource not found
  - **`BadRequestError`** (HTTP 400/422): Request validation failed
  - **`RateLimitError`** (HTTP 429): Rate limit exceeded
  - **`InternalServerError`** (HTTP 5xx): Server-side errors

**Exception Attributes:**
- `message` (str): Human-readable error message
- `status_code` (int): HTTP status code (for `APIStatusError` subclasses)
- `response_body` (str): Raw response body for debugging

---

## WebSocket Live API (Detailed)

The asynchronous client provides a Gemini-style live API over a persistent
WebSocket connection. The SDK derives the WebSocket URL automatically from
`CORTEXA_CORE_BASE_URL`:

```text
http://127.0.0.1:8000/ -> ws://127.0.0.1:8000/api/core/ws
https://api.cortexa.ai/ -> wss://api.cortexa.ai/api/core/ws
```

**Key Features:**
- Bidirectional communication over a single persistent connection
- Real-time text streaming
- Turn-based conversation with turn completion markers
- Custom system instructions per session
- Optional metadata and configuration

**Complete Example:**

```python
import asyncio
from cortexa_sdk import AsyncCortexaClient, LiveConnectConfig


async def main():
    async with AsyncCortexaClient(api_key="your_api_key") as client:
        # Configure the live session
        config = LiveConnectConfig(
            response_modalities=["TEXT"],
            system_instruction="You are a helpful assistant. Respond concisely.",
        )

        # Connect and establish session
        async with client.live.connect(config=config) as session:
            # Define message receiver task
            async def receive_messages():
                async for response in session.receive():
                    # Print streamed text as it arrives
                    if response.text:
                        print(response.text, end="", flush=True)
                    
                    # Detect turn completion
                    if (
                        response.server_content
                        and response.server_content.turn_complete
                    ):
                        print("\n--- Turn Complete ---\n")

            # Start receiving in background
            receive_task = asyncio.create_task(receive_messages())
            
            # Send first message
            await session.send(
                input="Explain why dark controls are required in ICH Q1B photostability testing.",
                end_of_turn=True,
            )

            # Wait for response
            await asyncio.sleep(5)
            
            # Send another message in same session
            await session.send(
                input="What about light conditions?",
                end_of_turn=True,
            )

            await asyncio.sleep(5)
            
            # Clean up
            receive_task.cancel()
            await asyncio.gather(receive_task, return_exceptions=True)


if __name__ == "__main__":
    asyncio.run(main())
```

**How It Works:**

1. `client.live.connect()` returns an async context manager
2. Entering the context opens a WebSocket connection to `/api/core/ws`
3. Authentication is automatic using your API key (Bearer token)
4. Multiple `.send()` and `.receive()` calls operate on the same connection
5. Exiting the context gracefully closes the connection

**Message Flow:**

```
Client                          Server
  |                                |
  |--- session.send(text) -------->|
  |                                |
  |<-- response (streaming) -------|
  |<-- response.server_content.text|
  |<-- ... more text chunks ...    |
  |<-- turn_complete = True -------|
  |                                |
  |--- session.send(text) -------->|
  |<-- response (streaming) -------|
  |   ...
  |<-- connection closes ----------|
```

The Core application must expose a WebSocket route at `/ws` in its active
FastAPI entrypoint. With the default `/api/core` deployment prefix, the full
client endpoint is `/api/core/ws`.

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
    InternalServerError,
    PermissionDeniedError,
    NotFoundError,
    CortexaError,
)

with CortexaClient(api_key="your_api_key") as client:
    try:
        interaction = client.interactions.create(query="Hello")
    except AuthenticationError as e:
        print(f"Invalid API key: {e}")
        # Handle: Invalid or missing API key (HTTP 401)
    except PermissionDeniedError as e:
        print(f"Permission denied: {e}")
        # Handle: Valid key but lacks permission (HTTP 403)
    except RateLimitError as e:
        print(f"Rate limited: {e}")
        # Handle: Too many requests (HTTP 429)
        # The SDK will retry automatically up to max_retries times
    except BadRequestError as e:
        print(f"Invalid request: {e.response_body}")
        # Handle: Request validation failed (HTTP 400/422)
    except NotFoundError as e:
        print(f"Not found: {e}")
        # Handle: Resource not found (HTTP 404)
    except InternalServerError as e:
        print(f"Server error: {e.response_body}")
        # Handle: Cortexa server error (HTTP 5xx)
        # The SDK will retry automatically up to max_retries times
    except APIConnectionError as e:
        print(f"Connection error: {e}")
        # Handle: Cannot reach server at all (network issue)
        # The SDK will retry automatically up to max_retries times
    except CortexaError as e:
        print(f"Unexpected SDK error: {e}")
        # Catch-all for any other SDK error
```

**Error Handling Best Practices:**

1. **Check Authentication First**: Verify API key validity early using `client.ping.ping()`
2. **Handle Rate Limits Gracefully**: Implement exponential backoff for `RateLimitError`
3. **Distinguish Network vs. Application Errors**: Catch `APIConnectionError` separately
4. **Log Response Bodies**: Use `e.response_body` for debugging API errors
5. **Use Broad Catches Last**: Order specific exceptions before `CortexaError`

**Automatic Retry Behavior:**

The SDK automatically retries on:
- Connection errors (any `APIConnectionError`)
- HTTP 429 (rate limit)
- HTTP 5xx (server errors)

Retries use exponential backoff (2^attempt seconds) up to `max_retries` times.

---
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

## Advanced Features

### Custom Timeout and Retry Configuration

```python
# High-reliability configuration for critical queries
with CortexaClient(
    api_key="your_api_key",
    timeout=120.0,      # 2 minute timeout
    max_retries=5       # Retry up to 5 times
) as client:
    response = client.interactions.create(query="Critical query")
```

### Accessing Error Details

```python
from cortexa_sdk import BadRequestError, APIStatusError

try:
    response = client.interactions.create(query="test")
except BadRequestError as e:
    print(f"Status Code: {e.status_code}")
    print(f"Error Message: {str(e)}")
    print(f"Response Body: {e.response_body}")
    # Use for debugging API contract issues
except APIStatusError as e:
    print(f"HTTP {e.status_code}: {e.response_body}")
```

### Monitoring with Trace IDs

```python
import uuid
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def traced_query(api_key: str, question: str):
    """Query with distributed tracing."""
    trace_id = str(uuid.uuid4())
    logger.info(f"Starting query with trace_id={trace_id}")
    
    with CortexaClient(api_key=api_key) as client:
        response = client.interactions.create(
            query=question,
            trace_id=trace_id
        )
        
        logger.info(f"Completed query with trace_id={trace_id}")
        return response.response
```

---

## Troubleshooting

### "Invalid API Key" Error

```python
# Step 1: Verify your API key format
api_key = "your_api_key"
if not api_key.startswith("sk-"):
    print("⚠️  Warning: API key might be in wrong format")

# Step 2: Test with ping
try:
    with CortexaClient(api_key=api_key) as client:
        client.ping.ping()
    print("✓ API key is valid")
except AuthenticationError:
    print("✗ API key is invalid")
    print("Get a new key from your Cortexa Enterprise dashboard")
```

### "Cannot Connect to Server" Error

```python
from cortexa_sdk import APIConnectionError

try:
    with CortexaClient(api_key="your_api_key") as client:
        response = client.interactions.create(query="test")
except APIConnectionError as e:
    print("✗ Cannot reach Cortexa Core")
    print("Possible issues:")
    print("1. Cortexa Core is not running")
    print("2. Network/firewall is blocking connection")
    print("3. Wrong base URL configured")
    print("4. DNS resolution failure")
    print(f"\nError details: {e}")
```

### "Rate Limit" Errors

```python
from cortexa_sdk import RateLimitError
import time

# The SDK automatically retries rate limits
# But if you hit rate limit after all retries:

try:
    with CortexaClient(api_key="api_key", max_retries=5) as client:
        response = client.interactions.create(query="test")
except RateLimitError:
    print("Rate limit exceeded even after retries")
    print("Recommendations:")
    print("1. Increase max_retries in client config")
    print("2. Implement additional backoff in your code")
    print("3. Reduce query frequency")
    print("4. Contact Cortexa support to increase rate limit")
```

### WebSocket Connection Issues

```python
import asyncio
from cortexa_sdk import AsyncCortexaClient, APIConnectionError

async def test_websocket(api_key: str):
    """Diagnose WebSocket connection issues."""
    try:
        async with AsyncCortexaClient(api_key=api_key) as client:
            # First verify HTTP connectivity
            await client.ping.ping()
            print("✓ HTTP connectivity OK")
            
            # Then test WebSocket
            config = None  # Minimal config
            async with client.live.connect(config=config) as session:
                await session.send(input="test", end_of_turn=True)
                async for response in session.receive():
                    print(f"✓ Received: {response.text}")
                    break
    except APIConnectionError as e:
        print(f"✗ WebSocket connection failed: {e}")
    except Exception as e:
        print(f"✗ Unexpected error: {e}")

# Usage
asyncio.run(test_websocket("your_api_key"))
```

---

---

