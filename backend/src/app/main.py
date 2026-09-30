from fastapi import FastAPI, HTTPException, Depends, Response
from fastapi.responses import RedirectResponse
from .dependencies import get_query_token, get_token_header
from typing import Any, Union, Annotated
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from .routers import users, items, admin



from fastapi.security import OAuth2PasswordBearer
# app = FastAPI(dependencies=[Depends(get_query_token)])

# app.include_router(users.router)
# app.include_router(items.router)
# app.include_router(
# 	admin.router,
# 	prefix="/admin",
# 	tags=["admin"],
# 	dependencies=[Depends(get_token_header)],
# 	responses={418: {"description": "Im a teapot"}}
# )

# @app.get("/")
# async def root():
# 	return {"hello": "world"}

app = FastAPI()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


class User(BaseModel):
	username: str
	email: str | None = None
	full_name: str | None = None
	disabled: bool | None = None

def fake_decode_token(token):
	return User(
		username=token + "fakecoded", email="anis@d.com", full_name="anis djl"
	)

async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]):
	user = fake_decode_token(token)
	return user


@app.get("/users/me")
async def read_users_me(current_user: Annotated[User, Depends(get_current_user)]):
	return current_user


