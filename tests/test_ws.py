"""
tests/test_sdk_websocket.py

Integration test verifying Cortexa Enterprise SDK REST and WebSocket streaming interactions.
"""

from __future__ import annotations

import asyncio
import os
import time

from dotenv import load_dotenv

from cortexa_enterprise_sdk import CortexaEnterpriseClient
from cortexa_enterprise_sdk._live import LiveContextManager
from cortexa_enterprise_sdk.types.live import LiveConnectConfig

# Load variables from .env file
load_dotenv()

BASE_URL: str = os.getenv("CORTEXA_CORE_BASE_URL", "") or os.getenv(
    "CORTEXA_CORE_URL", "http://127.0.0.1:8000"
)
CORTEXA_APP_ID: str = os.getenv("CORTEXA_APP_ID", "")
CORTEXA_CLIENT_SECRET: str = os.getenv("CORTEXA_CLIENT_SECRET", "")
CORTEXA_LLM_CONFIG_ID: str = os.getenv("CORTEXA_LLM_CONFIG_ID", "")

LOCAL_WS_URL: str = "ws://127.0.0.1:8000/api/core/graphs/prod/ws"
QUERY_TEXT: str = (
    "According to the ICH Q1B photostability document in our knowledge base, "
    "why must dark controls (protected samples) be placed alongside the authentic "
    "sample during light exposure?"
)


async def run_websocket_demo() -> None:
    print(" 2. WEBSOCKET Response")
    print("==================================================")

    config = LiveConnectConfig(response_modalities=["TEXT"])
    turn_done_event = asyncio.Event()

    start_time = time.perf_counter()

    async with LiveContextManager(
        ws_url=LOCAL_WS_URL,
        app_id=CORTEXA_APP_ID,
        client_secret=CORTEXA_CLIENT_SECRET,
        llm_config_id=CORTEXA_LLM_CONFIG_ID,
        config=config,
    ) as session:

        async def receive_messages() -> None:
            try:
                async for response in session.receive():
                    if (
                        response.text
                        and response.server_content is not None
                        and not response.server_content.turn_complete
                    ):
                        print(response.text, end="", flush=True)

                    if (
                        response.server_content is not None
                        and response.server_content.turn_complete
                    ):
                        turn_done_event.set()
                        break
            except asyncio.CancelledError:
                pass
            except (
                ConnectionError,
                TimeoutError,
                OSError,
                ValueError,
                RuntimeError,
            ) as e:
                print(f"\n[Error in receive stream]: {e}")

        receive_task = asyncio.create_task(receive_messages())

        print("Sending prompt over WebSocket...\n")
        await session.send(input=QUERY_TEXT, end_of_turn=True)

        try:
            await asyncio.wait_for(turn_done_event.wait(), timeout=120.0)
        except TimeoutError:
            print("\n[Warning] Timed out waiting for response.")

        receive_task.cancel()
        await asyncio.gather(receive_task, return_exceptions=True)

    elapsed_time = time.perf_counter() - start_time
    print("\n\n--- WebSocket Turn Complete ---")
    print(f"Total Execution Time: {elapsed_time:.3f} seconds\n")


def run_sync_demo() -> None:
    print(" 1. REST Response")
    print("==================================================")

    start_time = time.perf_counter()
    with CortexaEnterpriseClient(
        app_id=CORTEXA_APP_ID,
        client_secret=CORTEXA_CLIENT_SECRET,
        llm_config_id=CORTEXA_LLM_CONFIG_ID,
        _base_url_override=BASE_URL,
    ) as client:
        response = client.interactions.create(
            query=QUERY_TEXT,
            entrypoint="event",
            graph_name="prod",
        )
    elapsed_time = time.perf_counter() - start_time

    print(f"Query   : {response.query}")
    print(f"Response:\n{response.response}")
    print(f"Total Execution Time: {elapsed_time:.3f} seconds\n")


async def main() -> None:
    await asyncio.to_thread(run_sync_demo)
    await run_websocket_demo()


if __name__ == "__main__":
    asyncio.run(main())
