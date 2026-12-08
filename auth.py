from typing import Annotated
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from .db import get_db
from .models import User
from .security import read_token

bearer = HTTPBearer(auto_error=False)


def current_user(
    creds: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
    db: Session = Depends(get_db),
) -> User:
    if not creds:
        raise HTTPException(401, "Authentication required")
    uid = read_token(creds.credentials)
    user = db.get(User, uid)
    if not user or not user.active:
        raise HTTPException(401, "User is unavailable")
    return user


def roles(*allowed: str):
    def check(user: User = Depends(current_user)):
        if user.role not in allowed:
            raise HTTPException(403, "Insufficient permissions")
        return user
    return check
