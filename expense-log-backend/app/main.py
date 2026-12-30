import sqlite3

from fastapi import Depends, FastAPI, HTTPException, status, Response
from app.database import init_db, get_connection
from app.schemas import ExpenseCreate, UserCredentials
from app.summary import summarize_expenses
from app.repository import fetch_user_expenses, insert_expense, remove_user_expense, update_user_expense

from app.security import (
    create_access_token,
    get_current_user_id,
    hash_password,
    verify_password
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
        return insert_expense(
            db_path,
            user_id,
            expense.description,
            expense.amount,
            expense.category,
        )

    @app.get("/api/expenses")
    def list_expenses(user_id: int = Depends(get_current_user_id)):
        expenses = fetch_user_expenses(db_path, user_id)
        return {
            "expenses": expenses,
            "summary": summarize_expenses(expenses),
        }

    @app.delete("/api/expenses/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
    def delete_expense(
            expense_id: int,
            user_id: int = Depends(get_current_user_id),
    ):
        if not remove_user_expense(db_path, expense_id, user_id):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Expense not found"
            )
        return Response(status_code=status.HTTP_204_NO_CONTENT)


    @app.put("/api/expenses/{expense_id}")
    def update_expense(
        expense_id: int,
        expense: ExpenseCreate,
        user_id: int = Depends(get_current_user_id),
    ):
        updated = update_user_expense(
            db_path,
            expense_id,
            user_id,
            expense.description,
            expense.amount,
            expense.category,
        )
        if not updated:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Expense not found",
            )
        return updated

    return app

app = create_app()


