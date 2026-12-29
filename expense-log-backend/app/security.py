from datetime import datetime, timedelta, timezone
import os

import jwt
from pwdlib import PasswordHash

JWT_SECRET_KEY = os.getenv(
    "JWT_SECRET_KEY",
    "dev-only-secret-key-change-in-production-32bytes",
)
JWT_ALGORITHM = "HS256"
TOKEN_EXPIRE_HOURS = 1

password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return password_hasher.verify(password, password_hash)


def create_access_token(user_id: int, username: str) -> str:
    payload = {
        "sub": str(user_id),
        "username": username,
        "exp": datetime.now(timezone.utc) + timedelta(hours=TOKEN_EXPIRE_HOURS),
    }
    return jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> dict:
    return jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])