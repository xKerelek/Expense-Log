from app.database import get_connection
from app.schemas import ExpenseCreate

def insert_expense(
    db_path: str,
    user_id: int,
    expense: ExpenseCreate,
) -> dict:
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO expenses (user_id, description, amount, category)
            VALUES (?, ?, ?, ?)
            """,
            (user_id, expense.description, expense.amount, expense.category),
        )
        expense_id = cursor.lastrowid
    return {
        "id": expense_id,
        **expense.model_dump()
    }

def fetch_user_expenses(
        db_path: str,
        user_id: int,
        category: str | None = None
) -> list[dict]:
    with get_connection(db_path) as conn:

        if category:
            rows = conn.execute(
                """
                SELECT id, description, amount, category
                FROM expenses
                WHERE user_id = ? AND category = ?
                ORDER BY id DESC
                """,
            (user_id, category),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT id, description, amount, category
                FROM expenses
                WHERE user_id = ?
                ORDER BY id DESC
                """,
                (user_id,),
            ).fetchall()
    return [dict(row) for row in rows]


def remove_user_expense(db_path: str, expense_id: int, user_id: int) -> bool:
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            "DELETE FROM expenses WHERE id = ? AND user_id = ?",
            (expense_id, user_id),
        )
    return cursor.rowcount > 0

def update_user_expense(
    db_path: str,
    expense_id: int,
    user_id: int,
    expense: ExpenseCreate,
) -> dict | None:
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            """
            UPDATE expenses
            SET description = ?, amount = ?, category = ?
            WHERE id = ? AND user_id = ?
            """,
            (expense.description, expense.amount, expense.category, expense_id, user_id),
        )
    if cursor.rowcount == 0:
        return None
    return {
        "id": expense_id,
        **expense.model_dump()
    }