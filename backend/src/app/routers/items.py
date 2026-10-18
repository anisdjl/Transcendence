"""
Note Hugo:

Routes dont j'ai besoin:
    - POST "" -> cree un nouvel utilisateur -> encoding
    - PATCH -> modifie un utilisateur : OK
    - DELETE -> Supprime un utilisateur
    - GET "/{user_id}/recommendations" -> renvoie la liste des offres recommendees pour cet user
"""

# router = APIRouter(
# 	prefix="/items", # nous sert a eviter de taper /items pour toutes les routes genre /items/{id} etc
# 	tags=['items'], # permet de regrouper toutes les sous-routes de cette route dans la doc fastapi
# 	dependencies=[Depends(get_token_header)],
# 	responses={404: {"description": "Not found"}},
# )

# fake_items_db = {"plumbus": {"name": "Plumbus"}, "gun": {"name": "Portal Gun"}}

# @router.get("/") # pas besoin de re specifier /items car on a mis le prefix donc maintenant /items == /
# async def read_items():
# 	return fake_items_db

# @router.get("/{item_id}")
# async def read_item(item_id: str):
# 	if item_id not in fake_items_db:
# 		raise HTTPException(status_code=404, detail="Item not found")
# 	return {"name": fake_items_db[item_id]["name"], "item_id": item_id}


# @router.put(
# 	"/{item_id}",
# 	tags=["custom"],
# 	responses={403: {"description": "operation forbidden"}},
# )
# async def update_item(item_id: str):
# 	if item_id != "plumbus":
# 		raise HTTPException(status_code=403, detail="you can only update the item: plumbus")
# 	return {"item_id": item_id, "name": "The great Plumbus"}
