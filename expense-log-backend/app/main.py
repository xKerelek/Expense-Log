from datetime import datetime, timedelta, timezone
import os
import sqlite3

from argon2 import PasswordHasher
from fastapi import FastAPI, HTTPException, status
import jwt
from pwdlib import PasswordHash

from app.schemas import UserCredentials

JWT_SECRET_KEY = os.getenv(
    "JWT_SECRET_KEY",
    "dev-only-secret-key-change-in-production-32bytes"
)
JWT_ALGORITHM = "HS256"
password_hasher = PasswordHash.recommended()

def create_app(db_path: str="expenses.db") -> FastAPI:
    app = FastAPI(title="Expenses-Log API")

    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
           CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
           )
           """
        )
    @app.post("/api/auth/register", status_code=status.HTTP_201_CREATED)
    def register(credentials: UserCredentials):
        hashed = password_hasher.hash(credentials.password)
        try:
            with sqlite3.connect(db_path) as conn:
                cursor = conn.execute(
                    "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                    (credentials.username, hashed),
                )
                user_id = cursor.lastrowid
        except sqlite3.IntegrityError:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User already exist"
            )
        return {"id": user_id, "username": credentials.username}

    @app.post("/api/auth/login")
    def login(credentials: UserCredentials):
        with sqlite3.connect(db_path) as conn:
            row = conn.execute(
                "SELECT id, username, password_hash FROM users WHERE username = ?",
                (credentials.username,)
            ).fetchone()

        if not row or not password_hasher.verify(credentials.password, row[2]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )

        payload = {
            "sub": str(row[0]),
            "username": row[1],
            "exp": datetime.now(timezone.utc) + timedelta(hours=1),
        }
        token = jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
        return {"access_token": token, "token_type": "bearer"}

    return app

app = create_app()


