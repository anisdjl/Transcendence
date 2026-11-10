"""
Websocket endpoints to register activity status.
"""


# Charger les amis em memoire au moment de la connexion  au websocket par un client -> run_in_threadpool

# Handshake avec cookie

# CORS : verifier l origine

# utiliser wss - websocket secure

# gerer les deconnexions dans des try/except

# rate limiting et taille des message limites
import uuid
from datetime import datetime, timezone
from typing import Annotated, Literal

from fastapi import (
    APIRouter,
    Depends,
    WebSocket,
    WebSocketDisconnect,
    WebSocketException,
)
from pydantic import BaseModel, Field
from sqlalchemy import case, or_, select

from app.database import session_local
from app.dependencies import StudentIdWsDep, get_current_student_profile
from app.models import Friendship

router = APIRouter(prefix="/api/ws-secure", tags=["ws-secure"])


# Lecture en db asynchrone uniquement a la premiere et derniere connexion

# Le ConnectionManager contient toutes les connexions en court
# Un client peut avoir plusieurs connexions (plusieurs onglets)


class FriendActivityStatus(BaseModel):
    friend_id: int
    status: Literal["offline", "online"]
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.UTC))
    type: Literal["status"] = "status"


class ClientConnections:
    """Connections for one client"""
    def __init__(self, client_id):
        self.id = client_id
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        """
        Ajout d'un socket
        """
        await websocket.accept()
        self.active_connections.append(websocket)

    async def disconnect(self, websocket: WebSocket):
        """
        suppression d un socket
        """
        self.active_connections.remove(websocket)



class ConnectionManager:
    """
    The ConnectionManager holds and manage all connections on the app.

    It stores active connections for each user and manage them with respect to their client_id.
    """
    def __init__(self):
        self.clients: dict[int, set[WebSocket]] = {}

    async def connect(self, client_id: int, websocket: WebSocket):
        """
        Si le client est nouveau, ajout du client
        Insertion du websocket
        """
        if client_id not in self.clients:
            self.clients[client_id] = ClientConnections(client_id)
            await self.clients[client_id].connect(websocket)
            self.broadcast(self, client_id, "online")
        else:
            await self.clients[client_id].connect(websocket)

    async def disconnect(self, client_id: int, websocket: WebSocket):
        """
        Suppression du websocket du client
        Si plus de connexions actives -> suppression du client
        """
        if client_id not in self.clients:
            return
        await self.clients[client_id].disconnect(websocket)
        if not self.clients[client_id].active_connections:
            del self.clients[client_id]
            await self.broadcast(client_id, "offline")

    async def broadcast(self, client_id: int, message: str):
        """
        Broadcasts the client activity status to its friends.
    
        Broadcasting occurs on first and last connection only.
        """
        # {"student_id": int, "message": "offline | online"}
        # friends_ids -> list of the ids of the friends of client_id
        friends_ids = [] # extract from db
        for friend_id in friends_ids:
            if friend_id in self.clients:
                for connection in self.clients[friend_id].active_connections:
                    data = await FriendActivityStatus(friend_id=client_id, message=message).model_dump_json()
                    await connection.send_json(data)
        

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

@router.websocket("")
async def websocket_endpoint(
    websocket: WebSocket,
    student_id: StudentIdWsDep
) -> None | set[int]:
    """
    Websocket handler.

    - profile: get_current_student_profile depends on get_current_user which handles the access-token cookie verification. -> Handhake
    """

    # verifier la connexion avant de l accepter
    await manager.connect(student_id, websocket)  # Quand une connexion arrive, le manager s execute

    try:
        while True:
            heartbeat = await websocket.receive_text()  # should be a Heartbeat
            # analyser que le heartbeat est bien recu et tou timeout ?
    finally:
        await manager.disconnect(student_id, websocket)


"""
Problemes a corriger :
- get_current_student_profile > get_current_user leve une HTTP Exception, pas adapte aux ws + ouvre une session via get_db qui reste ouverte toute la connexion. Il faut une variante de connexion pour les ws.
- 
"""