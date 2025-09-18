from datetime import datetime, timedelta, timezone
from typing import Optional
from jose import jwt, JWTError
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from app.core.config import settings
from app.crud import users as crud_users
from app.schemas.user import UserOut

import hashlib, os

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/token")

def hash_password(plain: str, salt: Optional[str] = None) -> str:
    if not salt:
        salt = os.urandom(16).hex()
    h = hashlib.sha256((salt + plain).encode("utf-8")).hexdigest()
    return f"{salt}${h}"

def verify_password(plain: str, stored: str) -> bool:
    try:
        salt, h = stored.split("$", 1)
        return hash_password(plain, salt) == stored
    except ValueError:
        return False

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=15))
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def decode_token(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None

def authenticate_user(username: str, password: str) -> Optional[UserOut]:
    user = crud_users.get_user(username)
    if not user:
        return None
    if not verify_password(password, user.password):  # user.password holds hash
        return None
    if user.status != "active":
        return None
    return user

async def get_current_user(token: str = Depends(oauth2_scheme)) -> UserOut:
    payload = decode_token(token)
    if not payload or "sub" not in payload:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    username = payload["sub"]
    user = crud_users.get_user(username)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user

async def get_current_active_user(user: UserOut = Depends(get_current_user)) -> UserOut:
    if user.status != "active":
        raise HTTPException(status_code=400, detail="Inactive user")
    return user

async def get_current_admin_user(user: UserOut = Depends(get_current_active_user)) -> UserOut:
    if user.user_type != "admin":
        raise HTTPException(status_code=403, detail="Admin privileges required")
    return user
