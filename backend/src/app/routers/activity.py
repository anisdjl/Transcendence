"""
Websocket endpoints to register activity status.
"""
import asyncio
import json
import logging
from datetime import datetime, timezone
from typing import Literal

from fastapi import (
    APIRouter,
    WebSocket,
    WebSocketDisconnect,
    status,
)
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, Field
from sqlalchemy import case, or_, select

from app.database import session_local
from app.dependencies import StudentIdWsDep
from app.models import Friendship

HEARTBEAT_TIMEOUT = 35

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/ws-secure", tags=["ws-secure"])


class FriendActivityStatus(BaseModel):
    friend_id: int
    status: Literal["offline", "online"]
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    type: Literal["status"] = "status"

class FriendsSnapshot(BaseModel):
    type: Literal["snapshot"] = "snapshot"
    online: list[int]


class ConnectionManager:
    """
    The ConnectionManager holds and manage all connections on the app.

    It stores active connections for each user and manage them with respect to their client_id.
    """
    def __init__(self):
        self.clients: dict[int, set[WebSocket]] = {}

    def register(self, client_id: int, websocket: WebSocket) -> bool:
        """
        Register the websockets to the client's active connections.
    
        Returns True if the client is new.
        """
        if client_id not in self.clients:
            self.clients[client_id] = {websocket}
            return True
        self.clients[client_id].add(websocket)
        return False

    def unregister(self, client_id: int, websocket: WebSocket) -> bool:
        """
        Unregisters the websocket from the client's connections.

        Returns True if the unregistered ws was the client's last.
        Delete the client if it has no more connection.
        """
        if self.clients.get(client_id) is None:
            return False
        self.clients[client_id].discard(websocket)
        if len(self.clients[client_id]) == 0:
            del self.clients[client_id]
            return True
        return False

    def online_among(self, friends_ids: set[int]) -> set[int]:
        """
        The client's friends connected in the ConnectionManager.
        """
        return friends_ids & self.clients.keys()

    async def broadcast(self, client_id: int, friends_ids: set[int], status: Literal["online", "offline"]):
        """
        Broadcasts the client activity status to its friends.
    
        Broadcasting occurs on first and last connection only.
        """
        
        payload = FriendActivityStatus(friend_id=client_id, status=status).model_dump_json()

        for friend_id in friends_ids:
            if friend_id in self.clients:
                snapshot = list(self.clients[friend_id])
                for ws in snapshot:
                    try:
                        await ws.send_text(payload)
                    except Exception:
                        logger.warning(
                            "Could not send status of student %s to student %s",
                            client_id, friend_id, exc_info=True,
                        )
        

def fetch_friend_ids(student_id: int) -> set[int]:
    """
    Loads the student ids of the friends of a student.
    """

    with session_local() as db:
        stmt = (
            select(
                case((Friendship.student_a_id == student_id, Friendship.student_b_id), else_=Friendship.student_a_id)
            )
            .where(
                or_(
                    Friendship.student_a_id == student_id,
                    Friendship.student_b_id == student_id
                )
            )
        )
        return set(db.scalars(stmt))


manager = ConnectionManager()

async def safe_close(websocket: WebSocket, code: int, reason: str) -> None:
    try:
        await websocket.close(code=code, reason=reason)
    except Exception:
        logger.warning(
            "Could not close the websocket of a student", exc_info=True,
        )


@router.websocket("")
async def websocket_endpoint(
    websocket: WebSocket,
    student_id: StudentIdWsDep
) -> None:
    """
    Websocket handler.
    """

    await websocket.accept()

    first = manager.register(student_id, websocket)
    try:
        friends_ids = await run_in_threadpool(fetch_friend_ids, student_id)
        if first and student_id in manager.clients:
            await manager.broadcast(student_id, friends_ids, "online")

        snapshot = FriendsSnapshot(online=sorted(manager.online_among(friends_ids)))
        await websocket.send_text(snapshot.model_dump_json())

        while True:
            raw = await asyncio.wait_for(websocket.receive_text(), timeout=HEARTBEAT_TIMEOUT)
            heartbeat = json.loads(raw)
            if not isinstance(heartbeat, dict) or heartbeat.get("type") != "ping":
                await safe_close(websocket, status.WS_1008_POLICY_VIOLATION, "Heartbeat protocol violation")
                return
            await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        pass
    except TimeoutError:
        await safe_close(websocket, 4000, "Heartbeat timeout")
    except json.JSONDecodeError:
        await safe_close(websocket, status.WS_1008_POLICY_VIOLATION, "Invalid json")
    finally:
        if manager.unregister(student_id, websocket):
            friends_ids = await run_in_threadpool(fetch_friend_ids, student_id)
            if student_id not in manager.clients:
                await manager.broadcast(student_id, friends_ids, "offline")
