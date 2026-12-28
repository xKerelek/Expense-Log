from pydantic import  BaseModel, Field, field_validator

class ExpenseCreate(BaseModel):
    description: str
    amount: float = Field(gt=0)
    category: str

    @field_validator("description")
    @classmethod
    def description_must_not_be_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Expense description cannot be empty")
        return value.strip()