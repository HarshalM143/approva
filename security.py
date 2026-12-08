from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import secrets
import jwt
from fastapi import HTTPException, status
from .config import get_settings

cfg = get_settings()


def hash_pwd(raw: str) -> str:
    salt = secrets.token_bytes(16)
    val = hashlib.scrypt(raw.encode(), salt=salt, n=2**14, r=8, p=1, dklen=64)
    return f"scrypt${salt.hex()}${val.hex()}"


def check_pwd(raw: str, saved: str) -> bool:
    try:
        kind, salt_hex, hash_hex = saved.split("$", 2)
        if kind != "scrypt":
            return False
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(hash_hex)
        actual = hashlib.scrypt(raw.encode(), salt=salt, n=2**14, r=8, p=1, dklen=len(expected))
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False


def make_token(user_id: int) -> str:
    end = datetime.now(timezone.utc) + timedelta(minutes=cfg.access_token_minutes)
    return jwt.encode({"sub": str(user_id), "exp": end}, cfg.secret_key, algorithm="HS256")


def read_token(token: str) -> int:
    try:
        data = jwt.decode(token, cfg.secret_key, algorithms=["HS256"])
        return int(data["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")
