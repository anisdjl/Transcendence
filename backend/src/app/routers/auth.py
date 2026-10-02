from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from pwdlib import PasswordHash
import jwt
from jwt.exceptions import InvalidTokenError
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
import uuid

router = APIRouter(prefix="/auth", tags=["auth"])

SECRET_KEY = "8a4afcc792e7fd9123cd6fe86ec7858c71a7f30860854135ecdaeb860f09bee6"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

password_hash = PasswordHash.recommended()
DUMMY_HASH = password_hash.hash("dummypassword")

# Simulation de ta base de données globale
fake_db = {
    "users": [
        {
            "id": 1,
            "username": "johndoe",
            "email": "johndoe@example.com",
            "full_name": "John Doe",
            "hashed_password": "$argon2id$v=19$m=65536,t=3,p=4$wagCPXjifgvUFBzq4hqe3w$CYaIb8sB+wtD+Vu/P4uod1+Qof8h+1g7bbDlBID48Rc",
            "avatar_url": "https://cdn.intra.42.fr/users/default.png",
            "disabled": False,
        },
        {
            "id": 2,
            "username": "alice",
            "email": "alice@student.42.fr",
            "full_name": "Alice Wonderland",
            "hashed_password": "$argon2id$v=19$m=65536,t=3,p=4$wagCPXjifgvUFBzq4hqe3w$CYaIb8sB+wtD+Vu/P4uod1+Qof8h+1g7bbDlBID48Rc",
            "avatar_url": "https://cdn.intra.42.fr/users/alice.png",
            "disabled": False,
        },
        {
            "id": 3,
            "username": "bob42",
            "email": "bob@student.42.fr",
            "full_name": "Bob Builder",
            "hashed_password": "$argon2id$v=19$m=65536,t=3,p=4$wagCPXjifgvUFBzq4hqe3w$CYaIb8sB+wtD+Vu/P4uod1+Qof8h+1g7bbDlBID48Rc",
            "avatar_url": "https://cdn.intra.42.fr/users/bob.png",
            "disabled": True,
        },
    ],
    "games": [],
    "friends": [],
}

class RegisterRequest(BaseModel):
	name: str
	email: EmailStr
	password: str
	username: str
	user_type: str | None

class LoginRequest(BaseModel):
	email: EmailStr
	password: str

def verify_password(plain_password, hashed_password):
	""" to verify if the password entered by the user is the same than the one in the database"""
	return password_hash.verify(plain_password, hashed_password)

def get_password_hash(password):
	""" to hash the password entered by the user """
	return password_hash.hash(password)

def check_email_already_used(email: str):
	for user in fake_db:
		if user.lower() == email.lower():
			return True
	return False

def check_username_already_used(email: str):
	for user in fake_db:
		if user.lower() == email.lower():
			return True
	return False

@router.post("/register")
async def register_user(user: RegisterRequest):
	if check_email_already_used(user.email):
		raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already used")

	if check_username_already_used(user.username):
		raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already used")
	
	hashed_pw = get_password_hash(user.password)
	user_id = str(uuid.uuid4())
	token = jwt.encode({"user_id": user_id}, SECRET_KEY, ALGORITHM)

	return {"token": token, "user_id": user_id, "user_type": user.user_type}
