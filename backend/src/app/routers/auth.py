from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
from pwdlib import PasswordHash
import jwt
from jwt.exceptions import InvalidTokenError
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
import uuid
from pydantic_settings import BaseSettings, SettingsConfigDict
from ..database import get_db
from sqlalchemy import select
from ..models import User
from sqlalchemy.orm import Session
import string

class Settings(BaseSettings):
	secret_key: str
	algorithm: str = "HS256"
	access_token_expire_minutes: int = 30
	
	model_config = SettingsConfigDict(extra="ignore")

settings = Settings()


router = APIRouter(prefix="/auth", tags=["auth"])

password_hash = PasswordHash.recommended()
DUMMY_HASH = password_hash.hash("dummypassword")

class UserOut(BaseModel):
	id: int
	login: str
	email: EmailStr
	status: str
    
    class Config:
        from_attribute = True

class Register(BaseModel):
	first_name: str
	last_name: str
	login_stud: str
	email: EmailStr
	password: str

class Login(BaseModel):
	login_stud: str
	password: str

def check_email(email: str, db: Session):
	email_find = select(User).where(User.email == email)
	""" return the object if found or none"""
	existing_email = db.execute(email_find).scalar_one_or_none()
	return existing_email

def check_login(login: str, db: Session):
	login_find = select(User).where(User.login == login)
	existing_login = db.execute(login_find).scalar_one_or_none()
	return existing_login

def validate_password(password: str) -> bool:
  if len(password) < 8:
    return False

  has_upper = any(c.isupper() for c in password)
  has_lower = any(c.islower() for c in password)
  has_digit = any(c.isdigit() for c in password)
  has_special = any(c in string.punctuation for c in password)

  return has_upper and has_lower and has_digit and has_special


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def register(user: Register, db: Session = Depends(get_db)):
	"""Register thye new user, check if the email, login is not already used / check the psw if it contains maj min num"""

	if validate_password(user.password) is False:
		raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="invalid password, must contain at least 1 maj, 1 min, 1 num, 1 special character")

	if check_email(user.email, db) is not None:
		raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already used")
	
	if check_login(user.login_stud, db) is not None:
		raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Login already used")

   hashed_password = password_hash.hash(user.password)

    new_user = User(
        login=user.login_stud,
        email=user.email,
        password_hash=hashed_password,
    )
	
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
	
    
    return new_user












# class RegisterRequest(BaseModel):
# 	name: str
# 	email: EmailStr
# 	password: str
# 	username: str
# 	user_type: str | None

# class LoginRequest(BaseModel):
# 	email: EmailStr
# 	password: str

# def verify_password(plain_password, hashed_password):
# 	""" to verify if the password entered by the user is the same than the one in the database"""
# 	return password_hash.verify(plain_password, hashed_password)

# def get_password_hash(password):
# 	""" to hash the password entered by the user """
# 	return password_hash.hash(password)

# def check_email_already_used(email: str):
# 	for user in fake_db:
# 		if user.lower() == email.lower():
# 			return True
# 	return False

# def check_username_already_used(email: str):
# 	for user in fake_db:
# 		if user.lower() == email.lower():
# 			return True
# 	return False

# @router.post("/register")
# async def register_user(user: RegisterRequest):
# 	if check_email_already_used(user.email):
# 		raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already used")

# 	if check_username_already_used(user.username):
# 		raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already used")
	
# 	hashed_pw = get_password_hash(user.password)
# 	user_id = str(uuid.uuid4())
# 	token = jwt.encode({"user_id": user_id}, SECRET_KEY, ALGORITHM)

# 	return {"token": token, "user_id": user_id, "user_type": user.user_type}
