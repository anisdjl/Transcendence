
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import User
from .auth import settings
from sqlalchemy import or_, select
from .users import UserProfileOut, get_current_user
from .auth import validate_password, password_hash, settings

router = APIRouter(prefix="/api", tags=["pasword"])


class ChangePassword(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8)


@router.patch("/profile/password", status_code=status.HTTP_200_OK)
def change_password(
    new_user_password: ChangePassword,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not password_hash.verify(
        new_user_password.current_password, current_user.password_hash
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid current password"
        )

    if new_user_password.current_password == new_user_password.new_password:
    	raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="New password must be different from current password")
	
    if validate_password(new_user_password.new_password) is False:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="invalid password, must contain at least 1 maj, 1 min, 1 num, 1 special character")

    if validate_password(new_user_password.new_password) is False:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="invalid password, must contain at least 1 maj, 1 min, 1 num, 1 special character",
        )

    current_user.password_hash = password_hash.hash(new_user_password.new_password)

    db.commit()
    print(current_user.password_hash)
    return {"Message": "Password updated successfully"}
