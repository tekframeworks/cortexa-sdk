"""Integration smoke test for the live WebSocket endpoint."""

import asyncio
import os
import sys

import pytest

from cortexa_sdk import AsyncCortexaClient, LiveConnectConfig


@pytest.mark.asyncio
@pytest.mark.skipif(
    os.getenv("CORTEXA_RUN_LIVE_TESTS") != "1",
    reason="Set CORTEXA_RUN_LIVE_TESTS=1 to run the live integration test.",
)
async def test_live_websocket():
    async with AsyncCortexaClient(api_key="test-key") as client:
        config = LiveConnectConfig(
            response_modalities=["TEXT"],
            system_instruction="You are a helpful real-time assistant.",
        )
        async with client.live.connect(config=config) as session:
            turn_complete = asyncio.Event()

            async def receive_worker():
                async for response in session.receive():
                    if response.text:
                        sys.stdout.write(response.text)
                        sys.stdout.flush()
                    if response.type == "error":
                        print("\n--- Server Error ---")
                        turn_complete.set()
                    if (
                        response.server_content
                        and response.server_content.turn_complete
                    ):
                        print("\n--- Turn Complete ---")
                        turn_complete.set()

            receive_task = asyncio.create_task(receive_worker())
            await session.send(
                input=(
                    "According to the ICH Q1B photostability document in our knowledge "
                    "base, why must dark controls (protected samples) be placed "
                    "alongside the authentic sample during light exposure?"
                ),
                end_of_turn=True,
            )
            try:
                await asyncio.wait_for(turn_complete.wait(), timeout=120)
            except TimeoutError:
                pytest.fail("Timed out waiting for Core response")
            finally:
                receive_task.cancel()
                await asyncio.gather(receive_task, return_exceptions=True)
