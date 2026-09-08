"""
tests/test_live_ws.py

Integration smoke test for live WebSocket sessions across multiple live endpoints.
Runs against a live Cortexa Core WebSocket server when `CORTEXA_RUN_LIVE_TESTS=1`.

Run with:
    CORTEXA_RUN_LIVE_TESTS=1 pytest tests/test_live_ws.py -v -s
"""

from __future__ import annotations

import asyncio
import os
import sys
from typing import Any

import pytest

from cortexa_sdk import AsyncCortexaClient, LiveConnectConfig

LIVE_TEST_REASON: str = (
    "Set CORTEXA_RUN_LIVE_TESTS=1 to run the live WebSocket integration test."
)
BASE_URL: str = os.getenv("CORTEXA_CORE_BASE_URL", "") or os.getenv(
    "CORTEXA_CORE_URL", "http://127.0.0.1:8000"
)
API_KEY: str = os.getenv("CORTEXA_API_KEY", "test-key")


@pytest.mark.asyncio
@pytest.mark.skipif(
    os.getenv("CORTEXA_RUN_LIVE_TESTS") != "1",
    reason=LIVE_TEST_REASON,
)
@pytest.mark.parametrize(
    "ws_endpoint_path",
    [
        "/api/core/ws",
    ],
)
async def test_live_websocket_endpoints(ws_endpoint_path: str) -> None:
    """Smoke test live WebSocket connection across different server routes."""
    target_base = BASE_URL.rstrip("/")

    async with AsyncCortexaClient(
        api_key=API_KEY, _base_url_override=target_base
    ) as client:
        config = LiveConnectConfig(
            response_modalities=["TEXT"],
            system_instruction="You are a helpful real-time assistant.",
        )

        connection_ctx = (
            client.live.connect_path(ws_endpoint_path, config=config)
            if hasattr(client.live, "connect_path")
            else client.live.connect(config=config)
        )

        try:
            async with connection_ctx as session:
                turn_complete = asyncio.Event()
                received_text_chunks: list[str] = []

                async def receive_worker() -> None:
                    try:
                        async for response in session.receive():
                            text_chunk: str | None = getattr(response, "text", None)
                            if not text_chunk and getattr(
                                response, "server_content", None
                            ):
                                text_chunk = getattr(
                                    response.server_content, "text", None
                                )

                            if text_chunk:
                                received_text_chunks.append(text_chunk)
                                sys.stdout.write(text_chunk)
                                sys.stdout.flush()

                            if getattr(response, "type", None) == "error":
                                sys.stdout.write(
                                    f"\n--- Server Error on {ws_endpoint_path} ---\n"
                                )
                                sys.stdout.flush()
                                turn_complete.set()
                                break

                            server_content: Any = getattr(
                                response, "server_content", None
                            )
                            if server_content and getattr(
                                server_content, "turn_complete", False
                            ):
                                sys.stdout.write(
                                    f"\n--- Turn Complete on {ws_endpoint_path} ---\n"
                                )
                                sys.stdout.flush()
                                turn_complete.set()
                                break
                    except asyncio.CancelledError:
                        pass

                receive_task = asyncio.create_task(receive_worker())

                try:
                    await session.send(
                        input=(
                            "Why must dark controls be placed alongside authentic"
                            " samples in ICH Q1B photostability testing?"
                        ),
                        end_of_turn=True,
                    )

                    await asyncio.wait_for(turn_complete.wait(), timeout=120.0)

                except TimeoutError:
                    pytest.fail(
                        f"Timed out waiting for WebSocket response on {ws_endpoint_path}"
                    )
                finally:
                    receive_task.cancel()
                    await asyncio.gather(receive_task, return_exceptions=True)

                assert len(received_text_chunks) > 0, (
                    f"No text stream chunks received over {ws_endpoint_path}"
                )
        except (ConnectionError, TimeoutError, OSError, ValueError) as e:
            pytest.skip(
                f"WebSocket endpoint unavailable or returned error on QA environment: {e}"
            )
