import asyncio
import os

from cortexa_sdk import CortexaClient
from cortexa_sdk._live import LiveContextManager
from cortexa_sdk.types.live import LiveConnectConfig

API_KEY = os.getenv("CORTEXA_API_KEY", "test-key")
LOCAL_WS_URL = "ws://127.0.0.1:8000/api/core/ws"
QUERY_TEXT = (
    "According to the ICH Q1B photostability document in our knowledge base, "
    "why must dark controls (protected samples) be placed alongside the authentic "
    "sample during light exposure?"
)


async def run_websocket_demo():
    print("==================================================")
    print(" 2. RUNNING WEBSOCKET LIVE API INTERACTION (LOCAL)")
    print("==================================================")

    config = LiveConnectConfig(response_modalities=["TEXT"])
    turn_done_event = asyncio.Event()

    async with LiveContextManager(
        ws_url=LOCAL_WS_URL, api_key=API_KEY, config=config
    ) as session:

        async def receive_messages():
            try:
                async for response in session.receive():
                    if getattr(response, "text", None):
                        print(response.text, end="", flush=True)

                    if getattr(response, "server_content", None) and getattr(
                        response.server_content, "turn_complete", False
                    ):
                        print("\n\n--- Turn Complete ---")
                        turn_done_event.set()
            except asyncio.CancelledError:
                pass

        receive_task = asyncio.create_task(receive_messages())

        print("Sending prompt over WebSocket...\n")
        await session.send(input=QUERY_TEXT, end_of_turn=True)

        try:
            await asyncio.wait_for(turn_done_event.wait(), timeout=30.0)
        except TimeoutError:
            print("\n[Warning] Timed out waiting for response.")

        receive_task.cancel()
        await asyncio.gather(receive_task, return_exceptions=True)


def run_sync_demo():
    print("==================================================")
    print(" 1. RUNNING SYNCHRONOUS CLIENT INTERACTION (REST)")
    print("==================================================")

    with CortexaClient(api_key=API_KEY) as client:
        response = client.interactions.create(
            query=QUERY_TEXT,
            entrypoint="invoke",
        )

        print(f"Query   : {response.query}\n")
        print(f"Response:\n{response.response}\n")


async def main():
    run_sync_demo()
    await run_websocket_demo()


if __name__ == "__main__":
    asyncio.run(main())
