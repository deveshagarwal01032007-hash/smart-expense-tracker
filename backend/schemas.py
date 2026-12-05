import datetime as dt
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class TransactionCreate(BaseModel):
    date: dt.date
    description: str = Field(..., min_length=1, max_length=255)
    amount: float = Field(..., gt=0, description="Amount must be greater than 0")
    # If category is omitted (None), our NLP model will predict it automatically
    category: Optional[str] = Field(default=None, max_length=100)


class TransactionUpdate(BaseModel):
    date: Optional[dt.date] = None
    description: Optional[str] = Field(default=None, min_length=1, max_length=255)
    amount: Optional[float] = Field(default=None, gt=0)
    category: Optional[str] = Field(default=None, max_length=100)


class TransactionResponse(BaseModel):
    id: int
    date: dt.date
    description: str
    amount: float
    category: str
    confidence: Optional[float] = None
    is_auto_categorized: bool

    model_config = ConfigDict(from_attributes=True)


class CategoryPrediction(BaseModel):
    description: str
    predicted_category: str
    confidence: float
    all_probabilities: dict[str, float]


class ForecastResponse(BaseModel):
    year_month: str
    day_of_month: int
    days_in_month: int
    spent_so_far: float
    tx_count_so_far: int
    projected_month_end: float
    expected_remaining: float