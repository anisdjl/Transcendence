from fastapi import FastAPI, HTTPException, Depends
from .dependencies import get_query_token, get_token_header

from pydantic import BaseModel
from sqlalchemy.orm import Session
from .routers import users, items, admin

# app = FastAPI(dependencies=[Depends(get_query_token)])
app = FastAPI()
# app.include_router(users.router)
# app.include_router(items.router)
# app.include_router(
# 	admin.router,
# 	prefix="/admin",
# 	tags=["admin"],
# 	dependencies=[Depends(get_token_header)],
# 	responses={418: {"description": "Im a teapot"}}
# )

@app.get("/")
async def root():
	return {"message": "Hello Bigger Applications!"}

class Item(BaseModel):
	name: str
	description: str | None = None
	price: float
	tax: float | None = None
	tags: list[str] = [] # = [] sert a init

@app.post("/test/", response_model=Item)
async def create_item(item: Item)-> Item:
	return item

@app.get("/test/")
async def read_items()-> list[Item]:
	return [ Item(name="gun", price=42), Item(name="gon", price=43) ]