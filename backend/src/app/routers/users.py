"""
Note Hugo:

Routes dont j'ai besoin:
    - POST "" -> cree un nouvel utilisateur -> encoding
    - PATCH -> modifie un utilisateur : OK
    - DELETE -> Supprime un utilisateur
    - GET "/{user_id}/recommendations" ->
    renvoie la liste des offres recommendees pour cet user
"""

from fastapi import APIRouter

router = APIRouter(prefix="/profile", tags=["profile"])

# Delete endpoint ?
# @router.delete()
