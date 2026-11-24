import base64
import secrets
import string
from datetime import UTC, datetime, timedelta
from io import BytesIO
from typing import Annotated

import httpx
import jwt
import pyotp
import qrcode
from fastapi import (
    APIRouter,
    BackgroundTasks,
    Cookie,
    Depends,
    HTTPException,
    Request,
    Response,
    status,
)
from fastapi.security import OAuth2PasswordRequestForm
from pwdlib import PasswordHash
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.dependencies import get_current_user, get_db
from app.routers.admin import get_current_admin_staff_user
from app.services.email import send_email_staff_acc, send_email_welcome
from app.services.game import (
    update_daily_presence,
)
from app.services.vault_client import get_vault_secrets_async
from app.settings import settings

from ..models import StudentProfile, User
from ..ratelimiting import limiter
from ..services.profile_picture import import_42_profile_picture

FORTY_TWO_URL_ME = "https://api.intra.42.fr/v2/me"
FORTY_TWO_TOKEN_URL = "https://api.intra.42.fr/oauth/token"

router = APIRouter(prefix="/api/auth", tags=["auth"])

password_hash = PasswordHash.recommended()
DUMMY_HASH = password_hash.hash("dummypassword")


class Verify2faLogin(BaseModel):
    code: str = Field(min_length=6, max_length=6)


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
    level: float = 0.0
    campus: str = Field(min_length=1)
    phone: str | None = None
    bio: str | None = None


class Register_staff(BaseModel):
    email: EmailStr
    login_staff: str


class LoginWithFortyTwo(BaseModel):
    code: str


class Verfiy2FARequest(BaseModel):
    code: str = Field(min_length=6, max_length=6)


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


@router.post("/register/student", status_code=status.HTTP_201_CREATED)
@limiter.limit("10/minute")
def register_student(
    user: Register_stud,
    request: Request,
    response: Response,
    background_tasks: BackgroundTasks,
    db: Annotated[Session, Depends(get_db)],
):
    """
    Register the new user as a student.

    - Check if the email, login is not already used;
    - Check the password format validity;
    - Initialize the student profile;
    """

    if validate_password(user.password) is False:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            # Stable code, mapped by the frontend. Rules: >= 8 chars,
            # 1 upper, 1 lower, 1 digit, 1 special character.
            detail="Invalid password",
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
        student_profile=StudentProfile(
            first_name=user.first_name,
            last_name=user.last_name,
            cursus=True,
            level=user.level,
            campus=user.campus,
            phone=user.phone,
            bio=user.bio,
            created_at=datetime.now(),
            updated_at=datetime.now(),
            # Should we add any other init values ?
        ),
    )

    # On user create

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    at = create_access_token(data={"sub": str(new_user.id), "role": new_user.role})

    response.set_cookie(
        key="access_token",
        value=at,
        samesite="lax",
        httponly=True,
        secure=True,
    )
    background_tasks.add_task(send_email_welcome, new_user.email, new_user.login)
    return {
        "user_id": new_user.id,
        "role": new_user.role,
        "login": new_user.login,
    }


@router.post("/register/staff", status_code=status.HTTP_201_CREATED)
@limiter.limit("10/minute")
def register_staff(
    user: Register_staff,
    request: Request,
    background_tasks: BackgroundTasks,
    current_user: Annotated[User, Depends(get_current_admin_staff_user)],
    db: Annotated[Session, Depends(get_db)],
):
    """Register the new user, check if the email, login is not already used /\
 check the psw if it contains maj min num"""

    if check_email(user.email, db) is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Email already used"
        )

    if check_login(user.login_staff, db) is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Login already used"
        )
    default_passwd = secrets.token_urlsafe(8) + "K*"
    hashed_password = password_hash.hash(default_passwd)

    new_user = User(
        login=user.login_staff,
        email=user.email,
        password_hash=hashed_password,
        role="staff",
        created_at=datetime.now(),
        updated_at=datetime.now(),
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    background_tasks.add_task(
        send_email_staff_acc, user.email, user.login_staff, default_passwd
    )

    return {
        "user_id": new_user.id,
        "role": new_user.role,
        "login": new_user.login,
    }


def get_user_by_login_or_email(db: Session, identifier: str) -> User | None:
    query_db = select(User).where(
        or_(User.login == identifier, User.email == identifier)
    )
    return db.execute(query_db).scalar_one_or_none()


def authentificate_user(username: str, password: str, db: Session):
    user = get_user_by_login_or_email(db, username)
    if not user or not user.password_hash:
        return False

    if user:
        is_valid = password_hash.verify(password, user.password_hash)
    else:
        password_hash.verify(password, DUMMY_HASH)
        is_valid = False

    if is_valid is False:
        return None
    return user


@router.post("/login/verify-2fa-code")
@limiter.limit("10/minute")
def verify_2fa_code(
    payload: Verify2faLogin,
    request: Request,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
    temp_auth_token: Annotated[str | None, Cookie()] = None,
):

    if not temp_auth_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Expired token"
        )

    try:
        payload_jwt = jwt.decode(
            temp_auth_token, settings.secret_key, algorithms=[settings.algorithm]
        )

        if payload_jwt.get("scope") != "2fa_pending":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Invalid token"
            )
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired"
        )
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
        )

    user_id = payload_jwt.get("sub")

    user = db.scalar(select(User).where(User.id == int(user_id)))

    totp = pyotp.TOTP(user.a2f)
    if not totp.verify(payload.code, valid_window=1):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="2fa code is invalid"
        )

    access_token = create_access_token(
        data={"sub": str(user.id)},
    )
    response.delete_cookie(key="temp_auth_token")

    if getattr(user, "student_profile", None):
        update_daily_presence(db, user.student_profile.id)
        db.commit()

    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        samesite="lax",
        secure=True,
        max_age=86400,
    )

    return {
        "require_2fa": False,
        "user_id": user.id,
        "role": user.role,
        "login": user.login,
    }


@router.post("/login")
@limiter.limit("10/minute")
def login_path(
    request: Request,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
):
    user = authentificate_user(form_data.username, form_data.password, db)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect login or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if user.is_a2f_enabled:
        tmp_token = create_access_token(
            data={"sub": str(user.id), "scope": "2fa_pending"},
            expires_delta=timedelta(minutes=5),
        )

        response.set_cookie(
            key="temp_auth_token",
            value=tmp_token,
            httponly=True,  # empeche le vol du cookie le navigateur ne le donneras jamais
            secure=True,  # il ne renvoie jamais le cookie si la connexion n'est pas chiffre https
            samesite="lax",  # empeche le cookie de voyager si la requete vient d'un autre site
            max_age=300,
        )
        return {"require_2fa": True}

    access_token = create_access_token(data={"sub": str(user.id), "role": user.role})

    if getattr(user, "student_profile", None):
        update_daily_presence(db, user.student_profile.id)
        db.commit()

    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=86400,
    )
    return {
        "require_2fa": False,
        "user_id": user.id,
        "role": user.role,
        "login": user.login,
    }


@router.post("/42/login")
@limiter.limit("10/minute")
async def login_with_42(
    payload: LoginWithFortyTwo,
    request: Request,
    response: Response,
    db: Annotated[Session, Depends(get_db)],
):
    vault_secrets = await get_vault_secrets_async()
    async with httpx.AsyncClient() as client:
        token_res = await client.post(
            FORTY_TWO_TOKEN_URL,
            data={
                "grant_type": "authorization_code",
                "client_id": vault_secrets.uid_api_42,
                "client_secret": vault_secrets.secrets_key_42,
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
            FORTY_TWO_URL_ME,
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

            cursus_users = data.get("cursus_users", [])
            user_level = 0.0

            for cu in cursus_users:
                if (
                    cu.get("cursus_id") == 21
                    or cu.get("cursus", {}).get("slug") == "42cursus"
                ):
                    user_level = cu.get("level", 0.0)
                    break
            else:
                if cursus_users:
                    user_level = cursus_users[-1].get("level", 0.0)

            campus_list = data.get("campus", [])
            campus_name = campus_list[0].get("name") if campus_list else None

            user = User(
                login=username,
                email=email,
                role=data.get("kind"),
                # embedding=[random.uniform(-0.1, 0.1) for _ in range(384)],
                student_profile=StudentProfile(
                    first_name=data.get("first_name"),
                    last_name=data.get("last_name"),
                    cursus=True,
                    level=user_level,
                    campus=campus_name,
                ),
            )
            db.add(user)
            db.commit()
            db.refresh(user)

        # On every 42 login, so that an account whose first import failed
        # gets its avatar later. Does nothing if the user already has one.
        await import_42_profile_picture(client, data, user, db, token_42)

        if user.is_a2f_enabled:
            tmp_token = create_access_token(
                data={"sub": str(user.id), "scope": "2fa_pending"},
                expires_delta=timedelta(minutes=5),
            )

            response.set_cookie(
                key="temp_auth_token",
                value=tmp_token,
                httponly=True,  # empeche le vol du cookie le navigateur ne le donneras jamais
                secure=True,  # il ne renvoie jamais le cookie si la connexion n'est pas chiffre https
                samesite="lax",  # empeche le cookie de voyager si la requete vient d'un autre site
                max_age=300,
            )
            return {"require_2fa": True}

        jwt_token = create_access_token(data={"sub": str(user.id)})

        if getattr(user, "student_profile", None):
            update_daily_presence(db, user.student_profile.id)
            db.commit()

        response.set_cookie(
            key="access_token",
            value=jwt_token,
            max_age=86400,
            httponly=True,
            samesite="lax",
            secure=True,
        )

        return {
            "user_id": user.id,
            "role": user.role,
            "login": user.login,
        }


@router.post("/2fa/setup")
@limiter.limit("10/minute")
def generate_2fa_qrcode(
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    if user.is_a2f_enabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="2fa is already activated on this device",
        )

    secret = pyotp.random_base32()

    user.a2f = secret
    db.commit()

    totp_uri = pyotp.totp.TOTP(secret).provisioning_uri(
        name=user.email,
        issuer_name="transcendence",
    )

    qr = qrcode.make(totp_uri)
    buffer = BytesIO()  # est un fichier temporaire stocké directement dans la RAM. Cela évite d'écrire une image PNG sur le disque dur du conteneur, de gérer des permissions ou de devoir la supprimer après
    qr.save(buffer, format="PNG")
    qr_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")

    return {
        "qr_code": f"data:image/png;base64,{qr_base64}",
        "secret": secret,
    }


@router.post("/2fa/enable")
@limiter.limit("10/minute")
def enable_2af(
    payload: Verfiy2FARequest,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    if not user.a2f:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No pending 2fa configuration",
        )

    if user.is_a2f_enabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="2fa is already enabled",
        )

    totp = pyotp.TOTP(user.a2f)

    if not totp.verify(payload.code, valid_window=1):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired token",
        )

    user.is_a2f_enabled = True
    db.commit()

    return {"message": "2fa enabled successfully"}


@router.post("/2fa/disable")
@limiter.limit("10/minute")
def disable_2af(
    payload: Verfiy2FARequest,
    request: Request,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
):
    if not user.a2f:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No pending 2fa configuration",
        )

    if user.is_a2f_enabled == False:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="2fa is already disable",
        )

    totp = pyotp.TOTP(user.a2f)

    if not totp.verify(payload.code, valid_window=1):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired token",
        )
    user.is_a2f_enabled = False
    db.commit()
    return {"message": "2fa disable successfully"}


@router.post("/logout")
@limiter.limit("10/minute")
def logout_user(request: Request, response: Response):
    response.delete_cookie(
        key="access_token",
        httponly=True,
        samesite="lax",
        secure=True,
    )
    return {"message": "Successfully logged out"}
