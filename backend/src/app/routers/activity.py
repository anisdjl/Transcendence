"""
Websocket endpoints to register activity status.
"""

import asyncio
import json
import logging
import time

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, status
from fastapi.concurrency import run_in_threadpool

from app.dependencies import StudentIdWsDep
from app.schemas.activity import FriendsSnapshot
from app.services.presence import fetch_friend_ids, manager

HEARTBEAT_TIMEOUT = 35
MIN_PING_INTERVAL = 5
MAX_CONNECTIONS_PER_STUDENT = 5

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/ws-secure", tags=["ws-secure"])


async def safe_close(websocket: WebSocket, code: int, reason: str) -> None:
    try:
        await websocket.close(code=code, reason=reason)
    except Exception:
        logger.warning(
            "Could not close the websocket of a student",
            exc_info=True,
        )


@router.websocket("")
async def websocket_endpoint(websocket: WebSocket, student_id: StudentIdWsDep) -> None:
    """
    Websocket handler.
    """

    await websocket.accept()

    if manager.connection_count(student_id) >= MAX_CONNECTIONS_PER_STUDENT:
        await safe_close(
            websocket, status.WS_1008_POLICY_VIOLATION, "Too many connections"
        )
        return

    first = manager.register(student_id, websocket)
    try:
        friends_ids = await run_in_threadpool(fetch_friend_ids, student_id)
        if first and student_id in manager.clients:
            await manager.broadcast(student_id, friends_ids, "online")

        snapshot = FriendsSnapshot(online=sorted(manager.online_among(friends_ids)))
        await websocket.send_text(snapshot.model_dump_json())

        last_ping: float | None = None
        while True:
            message = await asyncio.wait_for(
                websocket.receive(), timeout=HEARTBEAT_TIMEOUT
            )
            if message["type"] == "websocket.disconnect":
                raise WebSocketDisconnect(
                    message.get("code", status.WS_1000_NORMAL_CLOSURE)
                )
            raw = message.get("text")
            if raw is None:
                await safe_close(
                    websocket, status.WS_1003_UNSUPPORTED_DATA, "Text frames only"
                )
                return

            heartbeat = json.loads(raw)
            if not isinstance(heartbeat, dict) or heartbeat.get("type") != "ping":
                await safe_close(
                    websocket,
                    status.WS_1008_POLICY_VIOLATION,
                    "Heartbeat protocol violation",
                )
                return

            now = time.monotonic()
            if last_ping is not None and now - last_ping < MIN_PING_INTERVAL:
                await safe_close(
                    websocket, status.WS_1008_POLICY_VIOLATION, "Too frequent messages"
                )
                return
            last_ping = now
            await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        pass
    except TimeoutError:
        await safe_close(websocket, 4000, "Heartbeat timeout")
    except json.JSONDecodeError:
        await safe_close(websocket, status.WS_1008_POLICY_VIOLATION, "Invalid json")
    finally:
        if manager.unregister(student_id, websocket):
            try:
                friends_ids = await run_in_threadpool(fetch_friend_ids, student_id)
                if student_id not in manager.clients:
                    await manager.broadcast(student_id, friends_ids, "offline")
            except Exception:
                logger.exception(
                    "Could not broadcast offline status of student %s", student_id
                )
