import sqlite3
from fastapi import FastAPI, HTTPException, status

from app.schemas import UserCredentials
from app.security import create_access_token, hash_password, verify_password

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
        hashed = hash_password(credentials.password)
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

        if not row or not verify_password(credentials.password, row[2]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )

        token = create_access_token(row[0], row[1])
        return {"access_token": token, "token_type": "bearer"}

    return app

app = create_app()


