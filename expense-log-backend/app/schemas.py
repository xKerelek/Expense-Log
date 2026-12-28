from pydantic import  BaseModel, ConfigDict, Field

MAX_DESCRIPTION_LENGTH = 200
MAX_CATEGORY_LENGTH = 50

class ExpenseCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    description: str = Field(min_length=1, max_length=MAX_DESCRIPTION_LENGTH)
    amount: float = Field(gt=0)
    category: str = Field(min_length=1, max_length=MAX_CATEGORY_LENGTH)
