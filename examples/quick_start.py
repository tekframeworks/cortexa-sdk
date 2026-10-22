"""
examples/quick_start.py

Simple examples showing how to use the Cortexa SDK.
"""

from cortexa_sdk._exceptions import (
    APIConnectionError,
    AuthenticationError,
)

from cortexa_sdk import AsyncCortexaClient, CortexaClient, NotFoundError

# ============================================================================
# SYNC EXAMPLE: Ping to check connection, then query
# ============================================================================


def sync_example():
    """Synchronous example."""
    with CortexaClient(api_key="sk-your-api-key") as client:
        # Step 1: Check if connected to core
        try:
            ping_response = client.ping.ping()
            print(f"✓ Ping successful: {ping_response.status}")
        except APIConnectionError:
            print("✗ Cannot connect to Cortexa Core")
            return
        except AuthenticationError:
            print("✗ Invalid API key")
            return

        # Step 2: Send query to core
        try:
            response = client.interactions.create(query="What is machine learning?")
            print(f"\nQuery: {response.query}")
            print(f"Response: {response.response}")
        except (APIConnectionError, AuthenticationError, NotFoundError) as e:
            print(f"✗ Error: {e}")


# ============================================================================
# ASYNC EXAMPLE: Ping to check connection, then query
# ============================================================================


async def async_example():
    """Asynchronous example."""
    async with AsyncCortexaClient(api_key="sk-your-api-key") as client:
        # Step 1: Check if connected to core
        try:
            ping_response = await client.ping.ping()
            print(f"✓ Ping successful: {ping_response.status}")
        except APIConnectionError:
            print("✗ Cannot connect to Cortexa Core")
            return
        except AuthenticationError:
            print("✗ Invalid API key")
            return

        # Step 2: Send query to core
        try:
            response = await client.interactions.create(
                query="What is machine learning?"
            )
            print(f"\nQuery: {response.query}")
            print(f"Response: {response.response}")
        except (APIConnectionError, AuthenticationError, NotFoundError) as e:
            print(f"✗ Error: {e}")


# ============================================================================
# USAGE
# ============================================================================

if __name__ == "__main__":
    # Synchronous
    print("=== SYNC EXAMPLE ===")
    sync_example()

    # For async, uncomment and run with asyncio:
    # print("\n=== ASYNC EXAMPLE ===")
    # import asyncio
    # asyncio.run(async_example())
