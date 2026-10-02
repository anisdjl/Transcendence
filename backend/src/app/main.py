from fastapi import FastAPI, HTTPException, Depends, Response, status
# from fastapi.responses import RedirectResponse
from .dependencies import get_query_token, get_token_header
from typing import Any, Union, Annotated
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from .routers import users, items, admin, auth
from pwdlib import PasswordHash
import jwt
from jwt.exceptions import InvalidTokenError
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from datetime import datetime, timedelta, timezone
import httpx

from app.database import engine
from app.models import Base
import app.models

from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)


import app.models
from app.database import engine
from app.base import Base

app = FastAPI()


app.include_router(auth.router, prefix="/api")

# SECRET_KEY = "95a386ba4d20fa840206eff61c5a3ef9e5aff01326515b74bd9889e4a0cd1e96"
# ALGORITHM = "HS256"
# ACCES_TOKEN_EXPIRE_MINUTES = 30


# app = FastAPI()

# oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


# class Token(BaseModel):
# 	access_token: str
# 	token_type: str

# class TokenData(BaseModel):
# 	username: str | None = None

# class User(BaseModel):
# 	username: str
# 	email: str | None = None
# 	full_name: str | None = None
# 	disabled: bool | None = None

# class UserInDb(User):
# 	hashed_password: str

# password_hash = PasswordHash.recommended()
# DUMMY_HASH = password_hash.hash("dummypassword")


# fake_users_db = {
#     "johndoe": {
#         "username": "johndoe",
#         "full_name": "John Doe",
#         "email": "johndoe@example.com",
#         "hashed_password": "$argon2id$v=19$m=65536,t=3,p=4$wagCPXjifgvUFBzq4hqe3w$CYaIb8sB+wtD+Vu/P4uod1+Qof8h+1g7bbDlBID48Rc",
#         "disabled": False,
#     }
# }



# def verify_password(plain_password, hashed_password):
# 	return password_hash.verify(plain_password, hashed_password)

# def get_password_hash(password):
# 	return password_hash.hash(password)


# def authentificate_user(fake_db, username: str, password: str):
# 	user = get_user(fake_db, username)
# 	if not user:
# 		verify_password(password, DUMMY_HASH)
# 		return False
# 	if not verify_password(password, user.hashed_password):
# 		return False
# 	return user


# def create_access_token(data: dict, expires_delta: timedelta | None = None):
# 	to_encode = data.copy()
	
# 	if expires_delta:
# 		expire = datetime.now(timezone.utc) + expires_delta
# 	else:
# 		expire = datetime.now(timezone.utc) + timedelta(minutes=15)
	
# 	to_encode.update({"exp": expire})
# 	encode_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
# 	# print(encode_jwt)
# 	return encode_jwt

# def fake_hash_password(password: str):
# 	return "fakehashed" + password

# def get_user(db, username: str):
# 	if username in db:
# 		user_dict = db[username]
# 		return UserInDb(**user_dict)

# def fake_decode_token(token):
# 	user = get_user(fake_users_db, token)
# 	return user



# def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]):
# 	credentials_exception = HTTPException(
# 		status_code=status.HTTP_401_UNAUTHORIZED,
# 		detail="Could not validate credentials",
# 		headers={"WWW-Authenticate": "Bearer"},
# 	)
# 	try:
# 		payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
# 		username = payload.get("sub")
# 		if username is None:
# 			raise credentials_exception
		
# 		token_data = TokenData(username=username)
# 	except InvalidTokenError:
# 		raise credentials_exception
	
# 	user = get_user(fake_users_db, username=token_data.username)
# 	if user is None:
# 		raise credentials_exception
# 	return user



# async def get_current_active_user(current_user: Annotated[User, Depends(get_current_user)]):
# 	if current_user.disabled:
# 		raise HTTPException(status_code=400, detail="Inactive user")
# 	return current_user


# @app.post("/token")
# async def login_for_access_token(form_data: Annotated[OAuth2PasswordRequestForm, Depends()])-> Token:
# 	user = authentificate_user(fake_users_db, form_data.username, form_data.password)
# 	if not user:
# 		raise HTTPException(
#         	status_code=status.HTTP_401_UNAUTHORIZED,
#         	detail="Incorrect username or password",
#         	headers={"WWW-Authenticate": "Bearer"},
#         )
# 	acces_token_expires = timedelta(minutes=ACCES_TOKEN_EXPIRE_MINUTES)
# 	access_token = create_access_token(
# 		data={"sub": user.username}, expires_delta=acces_token_expires
# 	)
# 	return Token(access_token=access_token, token_type="bearer")

# @app.get("/users/me/")
# async def read_users_me(
# 	current_user: Annotated[User, Depends(get_current_active_user)],
# ) -> User:
# 	return current_user

# @app.get("/users/me/items/")
# async def read_own_items(current_user: Annotated[User, Depends(get_current_active_user)]):
# 	return [{"item_id": "Foo", "owner": current_user.username}]
