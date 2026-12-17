import asyncio
import itertools
import json
import os

from collections import defaultdict
from urllib.parse import urlencode

import httpx
import websockets

from dotenv import load_dotenv

from agents.incident_agent import analyze_incident
from agents.deployment_agent import analyze_deployment
from database.db import initialize_database, save_analysis


load_dotenv()

AGENT_ID = os.getenv("BAND_AGENT_ID")
API_KEY = os.getenv("BAND_API_KEY")

REST_URL = "https://app.band.ai"

WS_URL = (
    "wss://app.band.ai/api/v1/socket/websocket"
)

HEARTBEAT_SECONDS = 30

refs = itertools.count(1)

pending_joins = {}
room_locks = defaultdict(asyncio.Lock)

handled = set()
tasks = set()


# ==========================================
# FAILGUARD AI INTELLIGENCE
# ==========================================

async def forward_to_app(message):

    content = str(message.get("content", "")).strip()

    if not content:
        return "Please provide an IT incident or deployment description."

    print("\nNew message received from Band.")

    lower_content = content.lower()

    if lower_content.startswith("help"):

        return (
            "# FailGuard AI\n\n"
            "Remember. Learn. Prevent.\n\n"
            "Available commands:\n\n"
            "- incident: Describe an IT incident\n"
            "- deployment: Describe a planned deployment\n"
            "- help: Display available commands\n\n"
            "Historical evidence is retrieved using Hindsight.\n"
            "Recommendations require engineer verification."
        )

    if lower_content.startswith("deployment:"):

        description = content.split(":", 1)[1].strip()

        if not description:
            return "Please describe the planned deployment."

        print("Mode: Deployment Risk Assessment")

        response = await asyncio.to_thread(
            analyze_deployment,
            description,
            True
        )

        return (
            "# FailGuard AI - Deployment Risk Assessment\n\n"
            + response
        )

    if lower_content.startswith("incident:"):

        description = content.split(":", 1)[1].strip()

    else:

        description = content

    if not description:
        return "Please provide an incident description."

    print("Mode: Incident Analysis")

    response = await asyncio.to_thread(
        analyze_incident,
        description,
        True
    )

    await asyncio.to_thread(
        save_analysis,
        description,
        response,
        True
    )

    return (
        "# FailGuard AI - Incident Analysis\n\n"
        + response
    )


# ==========================================
# BACKGROUND TASK MANAGEMENT
# ==========================================

def task_finished(task):

    tasks.discard(task)

    if task.cancelled():
        return

    error = task.exception()

    if error:
        print("Background task error:", type(error).__name__)


def spawn(coro):

    task = asyncio.create_task(coro)

    tasks.add(task)

    task.add_done_callback(task_finished)


# ==========================================
# WEBSOCKET COMMUNICATION
# ==========================================

async def push(ws, topic, event):

    ref = str(next(refs))

    join_ref = ref if event == "phx_join" else None

    await ws.send(
        json.dumps([
            join_ref,
            ref,
            topic,
            event,
            {}
        ])
    )

    return ref


async def join(ws, topic):

    ref = str(next(refs))

    reply = asyncio.get_running_loop().create_future()

    pending_joins[ref] = reply

    try:

        await ws.send(
            json.dumps([
                ref,
                ref,
                topic,
                "phx_join",
                {}
            ])
        )

        status = await asyncio.wait_for(
            reply,
            timeout=30
        )

        if status != "ok":

            raise RuntimeError(
                f"Could not join {topic}: {status}"
            )

    finally:

        pending_joins.pop(ref, None)


async def heartbeat(ws):

    while True:

        await asyncio.sleep(HEARTBEAT_SECONDS)

        await push(
            ws,
            "phoenix",
            "heartbeat"
        )


# ==========================================
# PROCESS INCOMING MESSAGES
# ==========================================

async def handle(rest, room_id, message):

    async with room_locks[room_id]:

        message_id = message["id"]

        # Prevent the agent from replying to itself
        if message.get("sender_id") == AGENT_ID:
            return

        # Prevent duplicate processing
        if message_id in handled:
            return

        handled.add(message_id)

        base = (
            f"/api/v1/agent/chats/"
            f"{room_id}/messages"
        )

        try:

            claim = await rest.post(
                f"{base}/{message_id}/processing"
            )

            claim.raise_for_status()

            if claim.status_code == 204:

                handled.discard(message_id)

                return

        except Exception as error:

            handled.discard(message_id)

            print(
                "Message claim failed:",
                type(error).__name__
            )

            return

        try:

            reply = await forward_to_app(message)

            body = {
                "message": {
                    "content": reply,
                    "mentions": [
                        {
                            "id": message["sender_id"]
                        }
                    ]
                }
            }

            response = await rest.post(
                base,
                json=body
            )

            response.raise_for_status()

        except Exception as error:

            try:

                await rest.post(
                    f"{base}/{message_id}/failed",
                    json={
                        "error": type(error).__name__
                    }
                )

            finally:

                handled.discard(message_id)

            print(
                "Message processing failed:",
                type(error).__name__
            )

            return

        try:

            processed = await rest.post(
                f"{base}/{message_id}/processed"
            )

            processed.raise_for_status()

        except Exception as error:

            print(
                "Reply sent, but acknowledgement failed:",
                type(error).__name__
            )

            return

        print("AI response sent successfully!")


# ==========================================
# ROOM MANAGEMENT
# ==========================================

async def open_room(ws, rest, room_id):

    await join(
        ws,
        f"chat_room:{room_id}"
    )

    print("Room connected:", room_id)

    while True:

        response = await rest.get(
            f"/api/v1/agent/chats/"
            f"{room_id}/messages/next"
        )

        response.raise_for_status()

        if response.status_code == 204:
            return

        message = response.json()["data"]

        if message["id"] in handled:
            return

        if message.get("sender_id") == AGENT_ID:
            return

        await handle(
            rest,
            room_id,
            message
        )

        if message["id"] not in handled:
            return


async def list_rooms(rest):

    page = 1

    rooms = []

    while True:

        response = await rest.get(
            "/api/v1/agent/chats",
            params={
                "page": page,
                "page_size": 100
            }
        )

        response.raise_for_status()

        body = response.json()

        rooms.extend(body["data"])

        if page >= body["metadata"]["total_pages"]:
            return rooms

        page += 1


# ==========================================
# RECEIVE WEBSOCKET EVENTS
# ==========================================

async def receive(ws, rest):

    async for raw in ws:

        join_ref, ref, topic, event, payload = (
            json.loads(raw)
        )

        if event == "phx_reply":

            future = pending_joins.get(ref)

            if future and not future.done():

                future.set_result(
                    payload["status"]
                )

        elif event == "room_added":

            spawn(
                open_room(
                    ws,
                    rest,
                    payload["id"]
                )
            )

        elif event == "room_removed":

            await push(
                ws,
                f"chat_room:{payload['id']}",
                "phx_leave"
            )

        elif (
            event == "message_created"
            and topic.startswith("chat_room:")
        ):

            spawn(
                handle(
                    rest,
                    topic.removeprefix("chat_room:"),
                    payload
                )
            )


# ==========================================
# MAIN CONNECTION
# ==========================================

async def main():

    if not AGENT_ID or not API_KEY:

        raise ValueError(
            "Band credentials missing in .env"
        )

    initialize_database()

    print("=" * 55)
    print("FAILGUARD AI - BAND LIVE AGENT")
    print("=" * 55)

    headers = {
        "X-API-Key": API_KEY
    }

    query = urlencode({
        "agent_id": AGENT_ID,
        "vsn": "2.0.0"
    })

    async with (

        httpx.AsyncClient(
            base_url=REST_URL,
            headers=headers,
            timeout=30
        ) as rest,

        websockets.connect(
            f"{WS_URL}?{query}",
            additional_headers=headers
        ) as ws

    ):

        print("WebSocket connection: SUCCESS")

        receiver = asyncio.create_task(
            receive(ws, rest)
        )

        spawn(heartbeat(ws))

        try:

            await join(
                ws,
                f"agent_rooms:{AGENT_ID}"
            )

            print("Agent subscription: SUCCESS")

            rooms = await list_rooms(rest)

            await asyncio.gather(*(
                open_room(
                    ws,
                    rest,
                    room["id"]
                )
                for room in rooms
            ))

            print("Connected rooms:", len(rooms))

            print("\nFailGuard AI is listening...")
            print("Waiting for incident messages...")
            print("Press Ctrl+C to stop.\n")

            await receiver

        finally:

            receiver.cancel()

            for task in list(tasks):
                task.cancel()

            await asyncio.gather(
                receiver,
                *list(tasks),
                return_exceptions=True
            )


if __name__ == "__main__":

    try:

        asyncio.run(main())

    except KeyboardInterrupt:

        print("\nFailGuard AI disconnected.")

    except Exception as error:

        print(
            "\nConnection error:",
            type(error).__name__
        )