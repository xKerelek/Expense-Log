import sqlite3

import jwt
from fastapi import FastAPI, HTTPException, status, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.database import get_connection, init_db
from app.schemas import UserCredentials, ExpenseCreate
from app.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password
)

from app.summary import summarize_expenses

bearer_scheme = HTTPBearer(auto_error=False)

def get_current_user_id(
        credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> int:
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authentication token",
        )
    try:
        payload = decode_access_token(credentials.credentials)
        return int(payload["sub"])
    except (jwt.InvalidTokenError, KeyError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token",
        )

def create_app(db_path: str="expenses.db") -> FastAPI:
    app = FastAPI(title="Expenses-Log API")
    init_db(db_path)

    @app.post("/api/auth/register", status_code=status.HTTP_201_CREATED)
    def register(credentials: UserCredentials):
        hashed = hash_password(credentials.password)
        try:
            with get_connection(db_path) as conn:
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
        with get_connection(db_path) as conn:
            row = conn.execute(
                "SELECT id, username, password_hash FROM users WHERE username = ?",
                (credentials.username,)
            ).fetchone()

        if not row or not verify_password(credentials.password, row["password_hash"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )

        token = create_access_token(row["id"], row["username"])
        return {"access_token": token, "token_type": "bearer"}


    @app.post("/api/expenses", status_code=status.HTTP_201_CREATED)
    def create_expense(
            expense: ExpenseCreate,
            user_id: int = Depends(get_current_user_id),
    ):
        with get_connection(db_path) as conn:
            cursor = conn.execute(
                """
                INSERT INTO expenses(user_id, description, amount, category) VALUES (?, ?, ?, ?)
                """,
                (user_id, expense.description, expense.amount, expense.category)
            )
            expense_id = cursor.lastrowid
        return {
            "id": expense_id,
            "description": expense.description,
            "amount": expense.amount,
            "category": expense.category,
        }

    @app.get("/api/expenses")
    def list_expenses(user_id: int = Depends(get_current_user_id)):
        with get_connection(db_path) as conn:
            rows = conn.execute(
                """
                SELECT id, description, amount, category
                FROM expenses WHERE user_id = ?
                ORDER BY id DESC
                """,
                (user_id,)
            ).fetchall()
        expenses = [dict(row) for row in rows]
        return {
            "expenses": expenses,
            "summary": summarize_expenses(expenses),
        }
    return app

app = create_app()


