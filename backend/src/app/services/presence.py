"""
Presence service: in-memory registry of the students connected via websocket.

The registry lives in the process memory, so it only works with a single uvicorn worker.
"""

import logging
from typing import Literal

from fastapi import WebSocket
from sqlalchemy import case, or_, select

from app.database import session_local
from app.models import Friendship
from app.schemas.activity import FriendActivityStatus

logger = logging.getLogger(__name__)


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

    def connection_count(self, client_id: int) -> int:
        """
        Number of websockets currently open by the client.
        """
        return len(self.clients.get(client_id, ()))

    def is_online(self, client_id: int) -> bool:
        """
        True if the client has at least one open websocket.
        """
        return client_id in self.clients

    def online_among(self, friends_ids: set[int]) -> set[int]:
        """
        The client's friends connected in the ConnectionManager.
        """
        return friends_ids & self.clients.keys()

    async def broadcast(
        self,
        client_id: int,
        friends_ids: set[int],
        status: Literal["online", "offline"],
    ) -> None:
        """
        Broadcasts the client activity status to its friends.

        Broadcasting occurs on first and last connection only.
        """

        payload = FriendActivityStatus(
            friend_id=client_id, status=status
        ).model_dump_json()

        for friend_id in friends_ids:
            if friend_id in self.clients:
                snapshot = list(self.clients[friend_id])
                for ws in snapshot:
                    try:
                        await ws.send_text(payload)
                    except Exception:
                        logger.warning(
                            "Could not send status of student %s to student %s",
                            client_id,
                            friend_id,
                            exc_info=True,
                        )


def fetch_friend_ids(student_id: int) -> set[int]:
    """
    Loads the student ids of the friends of a student.
    """

    with session_local() as db:
        stmt = select(
            case(
                (Friendship.student_a_id == student_id, Friendship.student_b_id),
                else_=Friendship.student_a_id,
            )
        ).where(
            or_(
                Friendship.student_a_id == student_id,
                Friendship.student_b_id == student_id,
            )
        )
        return set(db.scalars(stmt))


manager = ConnectionManager()
