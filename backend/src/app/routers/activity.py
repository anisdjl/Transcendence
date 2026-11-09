"""
Websocket endpoints to register activity status.
"""


# Charger les amis em memoire au moment de la connexion au websocket par un client -> run_in_threadpool

# Handshake avec cookie

# CORS : verifier l origine

# utiliser wss - websocket secure

# gerer les deconnexions dans des try/except

# rate limiting et taille des message limites

from typing import Annotated

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.dependencies import get_current_student_profile
router = APIRouter(prefix="/api/ws-secure", tags=["ws-secure"])


# Lecture en db asynchrone uniquement a la premiere et derniere connexion

# Le ConnectionManager contient toutes les connexions en court
# Un client peut avoir plusieurs connexions (plusieurs onglets)

class ClientConnections:
    """Connections for one client"""
    def __init__(self, client_id):
        self.id = client_id
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        """
        Ajout d'un socket
        """
        pass

    async def disconnect(self, websocket: WebSocket):
        """
        suppression d un socket
        """
        pass



class ConnectionManager:
    """
    The ConnectionManager holds and manage all connections on the app.

    It stores active connections for each user and manage them with respect to their client_id.
    """
    def __init__(self):
        self.clients: dict[int, ClientConnections] = {}

    async def connect(self, client_id: int, websocket: WebSocket):
        """
        Si le client est nouveau, ajout du client
        Insertion du websocket
        """
        pass

    async def disconnect(self, client_id: int, websocket: WebSocket):
        """
        Suppression du websocket du client
        Si plus de connexions actives -> suppression du client
        """
        pass

    async def broadcast(self, client_id: int, message: str):
        # Si le client est nouveau : diffusion a ses amis ONLINE
        # si le client est supprime, diffusoin a ses amis OFFLINE
        pass


# Chargement en db ? thread pool ?

manager = ConnectionManager()

@router.websocket("")
async def websocket_endpoint(
    websocket: WebSocket,
    profile: get_current_student_profile
) -> None | set[int]:
    """
    Websocket handler.

    - profile: get_current_student_profile depends on get_current_user which handles the access-token cookie verification. -> Handhake
    """
    await manager.connect(profile.id, websocket)  # Quand une connexion arrive, le manager s execute

    try:
        data = await websocket.receive_text()  # should be a Heartbeat
    except WebSocketDisconnect:
        manager.disconnect(profile.id, websocket)
        if manager.clients[profile.id] is None:
            await manager.broadcast("Deconnexion du client")  # SI la deconnexion etait la derniere connexion du client ALORS
