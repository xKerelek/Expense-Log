import pytest
from pydantic import ValidationError
from app.schemas import ExpenseCreate

def test_valid_expense_is_accepted():
    expense = ExpenseCreate(description="Kawa", amount=15.50, category="Jedzenie")
    assert expense.description == "Kawa"
    assert expense.amount == 15.50
    assert expense.category == "Jedzenie"

def test_expense_rejects_non_positive_amount():
    with pytest.raises(ValidationError):
        ExpenseCreate(description="Kawa", amount=-5.0, category="Jedzenie")

    with pytest.raises(ValidationError):
        ExpenseCreate(description="Kawa", amount=0, category="Jedzenie")

def test_expense_rejects_empty_description():
    with pytest.raises(ValidationError):
        ExpenseCreate(description="", amount=10.0, category="Inne")