import sqlite3

from fastapi import Depends, FastAPI, HTTPException, status, Response, Request
from fastapi.middleware.cors import CORSMiddleware
from app.database import init_db
from app.schemas import ExpenseCreate, UserCredentials
from app.summary import summarize_expenses
from app.repository import (
    create_user,
    fetch_user_expenses,
    find_user_by_username,
    insert_expense,
    remove_user_expense,
    update_user_expense,
)
from app.csv_exporter import export_expenses_to_csv

from app.security import (
    create_access_token,
    get_current_user_id,
    hash_password,
    verify_password
)

ALLOWED_ORIGINS = ["http://localhost:5173", "http://127.0.0.1:5173"]
SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Content-Security-Policy": "default-src 'self'",
}

def create_app(db_path: str="expenses.db") -> FastAPI:
    app = FastAPI(title="Expenses-Log API")
    init_db(db_path)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=ALLOWED_ORIGINS,
        allow_methods=["GET", "POST", "PUT", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
    )

    @app.middleware("http")
    async def add_security_headers(request: Request, call_next):
        response = await call_next(request)
        for headers, value in SECURITY_HEADERS.items():
            response.headers[headers] = value
        return response

    @app.get("/api/health")
    def health():
        return {"status": "ok"}


    @app.post("/api/auth/register", status_code=status.HTTP_201_CREATED)
    def register(credentials: UserCredentials):
        hashed = hash_password(credentials.password)
        try:
            user_id = create_user(db_path, credentials.username ,hashed)
        except sqlite3.IntegrityError:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User already exist"
            )
        return {"id": user_id, "username": credentials.username}

    @app.post("/api/auth/login")
    def login(credentials: UserCredentials):
        user = find_user_by_username(db_path, credentials.username)

        if not user or not verify_password(credentials.password, user["password_hash"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )

        token = create_access_token(user["id"], user["username"])
        return {"access_token": token, "token_type": "bearer"}


    @app.post("/api/expenses", status_code=status.HTTP_201_CREATED)
    def create_expense(
            expense: ExpenseCreate,
            user_id: int = Depends(get_current_user_id),
    ):
        return insert_expense(db_path, user_id, expense)

    @app.get("/api/expenses")
    def list_expenses(category: str | None = None, user_id: int = Depends(get_current_user_id)):
        expenses = fetch_user_expenses(db_path, user_id, category)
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


    @app.get("/api/expenses/export")
    def export_expenses(
            category: str | None = None,
            user_id: int = Depends(get_current_user_id),
    ):
        expenses = fetch_user_expenses(db_path, user_id, category)
        csv_content = (export_expenses_to_csv(expenses))
        return Response(
            content=csv_content,
            media_type="text/csv; charset=utf-8",
            headers={"Content-Disposition": "attachment; filename=expenses.csv"},
        )

    @app.put("/api/expenses/{expense_id}")
    def update_expense(
        expense_id: int,
        expense: ExpenseCreate,
        user_id: int = Depends(get_current_user_id),
    ):
        updated = update_user_expense(db_path, expense_id, user_id, expense)

        if not updated:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Expense not found",
            )
        return updated

    return app

app = create_app()


