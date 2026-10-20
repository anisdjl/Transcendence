import random
import string
from datetime import UTC, datetime, timedelta

import httpx
import jwt
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from pwdlib import PasswordHash
from pydantic import BaseModel, ConfigDict, EmailStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import StudentProfile, User


class Settings(BaseSettings):
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str
    smtp_password: str
    email_from: str
    frontend_url: str
    uid_api_42: str
    secrets_key_42: str

    model_config = SettingsConfigDict(extra="ignore")


settings = Settings()

FROTY_TWO_URL_ME = "https://api.intra.42.fr/v2/me"
FORTY_TWO_TOKEN_URL = "https://api.intra.42.fr/oauth/token"

router = APIRouter(prefix="/auth", tags=["auth"])

password_hash = PasswordHash.recommended()
DUMMY_HASH = password_hash.hash("dummypassword")


class AccessToken(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    role: str
    login: str

    model_config = ConfigDict(from_attribute=True)


class Register_stud(BaseModel):
    first_name: str
    last_name: str
    login_stud: str
    email: EmailStr
    password: str
    level: float
    campus: str
    phone: str | None = None
    bio: str | None = None


class Register_staff(BaseModel):
    email: EmailStr
    password: str
    login_staff: str


class LoginWithFortyTwo(BaseModel):
    code: str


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


def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()

    expire = datetime.now(UTC) + (
        expires_delta
        if expires_delta
        else timedelta(minutes=settings.access_token_expire_minutes)
    )

    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(
        to_encode, settings.secret_key, algorithm=settings.algorithm
    )

    return encoded_jwt


@router.post(
    "/register/student", response_model=AccessToken, status_code=status.HTTP_201_CREATED
)
def register_student(user: Register_stud, db: Session = Depends(get_db)):
    """Register thye new user, check if the email, \
login is not already used / check the psw if it contains maj min num"""

    if validate_password(user.password) is False:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="invalid password, must contain at least 1 maj, 1 min,\
 1 num, 1 special character",
        )

    if check_email(user.email, db) is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Email already used"
        )

    if check_login(user.login_stud, db) is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Login already used"
        )

    hashed_password = password_hash.hash(user.password)

    new_user = User(
        login=user.login_stud,
        email=user.email,
        password_hash=hashed_password,
        role="student",
        embedding=[random.uniform(-0.1, 0.1) for _ in range(384)],
        student_profile=StudentProfile(
            first_name=user.first_name,
            last_name=user.last_name,
            cursus=True,
            level=user.level,
            campus=user.campus,
        ),
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    at = create_access_token(data={"sub": str(new_user.id), "role": new_user.role})

    return AccessToken(
        access_token=at,
        token_type="bearer",
        user_id=new_user.id,
        role=new_user.role,
        login=new_user.login,
    )


@router.post(
    "/register/staff", response_model=AccessToken, status_code=status.HTTP_201_CREATED
)
def register_staff(user: Register_staff, db: Session = Depends(get_db)):
    """Register thye new user, check if the email, login is not already used /\
 check the psw if it contains maj min num"""

    if validate_password(user.password) is False:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="invalid password, must contain at least 1 maj,\
 1 min, 1 num, 1 special character",
        )

    if check_email(user.email, db) is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Email already used"
        )

    if check_login(user.login_staff, db) is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Login already used"
        )

    hashed_password = password_hash.hash(user.password)

    new_user = User(
        login=user.login_staff,
        email=user.email,
        password_hash=hashed_password,
        role="staff",
        embedding=[
            random.uniform(-0.1, 0.1) for _ in range(384)
        ],  # have to delete by making it none in the db models
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    at = create_access_token(data={"sub": str(new_user.id), "role": new_user.role})

    return AccessToken(
        access_token=at,
        token_type="bearer",
        user_id=new_user.id,
        role=new_user.role,
        login=new_user.login,
    )


def get_user_by_login_or_email(db: Session, identifier: str) -> User | None:
    query_db = select(User).where(
        or_(User.login == identifier, User.email == identifier)
    )
    return db.execute(query_db).scalar_one_or_none()


def authentificate_user(username: str, password: str, db: Session):
    user = get_user_by_login_or_email(db, username)

    if user:
        is_valid = password_hash.verify(password, user.password_hash)
    else:
        password_hash.verify(password, DUMMY_HASH)
        is_valid = False

    if is_valid is False:
        return None
    return user


@router.post("/login", response_model=AccessToken)
def login_path(
    form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)
):
    user = authentificate_user(form_data.username, form_data.password, db)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect login or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(data={"sub": str(user.id), "role": user.role})

    return AccessToken(
        access_token=access_token,
        token_type="bearer",
        user_id=user.id,
        role=user.role,
        login=user.login,
    )


@router.post("/42/login")
async def login_with_42(payload: LoginWithFortyTwo, db: Session = Depends(get_db)):
    async with httpx.AsyncClient() as client:
        token_res = await client.post(
            FORTY_TWO_TOKEN_URL,
            data={
                "grant_type": "authorization_code",
                "client_id": settings.uid_api_42,
                "client_secret": settings.secrets_key_42,
                "code": payload.code,
                "redirect_uri": "https://localhost:2443/auth/callback",
            },
        )

        if token_res.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired token",
            )

        token_42 = token_res.json().get("access_token")

        user_res = await client.get(
            FROTY_TWO_URL_ME,
            headers={"Authorization": f"Bearer {token_42}"},
        )

        if user_res.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Cannot join 42 api for getting the profile",
            )

        data = user_res.json()
        email = data.get("email")
        login = data.get("login")

        user = db.query(User).filter(User.email == email).first()

        if not user:
            username = login
            if db.query(User).filter(User.login == username).first():
                username = f"{login}_42"

            user = User(
                login=username,
                email=email,
                role="student",
                embedding=[random.uniform(-0.1, 0.1) for _ in range(384)],
				password_hash="hdcbdhcbd"
                # pour le moment je ne sais pas comment s'appelle les variables
            )
            db.add(user)
            db.commit()
            db.refresh(user)

        jwt_token = create_access_token(data={"sub": str(user.id)})
        print(data)
        return {
            "access_token": jwt_token,
            "token_type": "bearer",
        }
