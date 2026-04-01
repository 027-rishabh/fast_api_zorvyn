"""
Pydantic schemas for Financial Records.

Defines request/response schemas for validation and serialization.
"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from app.models.record import RecordType


# ============== Financial Record Schemas ==============


class FinancialRecordBase(BaseModel):
    """Base schema for FinancialRecord."""

    amount: float = Field(..., gt=0, description="Amount must be positive")
    record_type: RecordType
    category: str = Field(..., min_length=1, max_length=100)
    date: datetime
    notes: Optional[str] = Field(None, max_length=500)


class FinancialRecordCreate(FinancialRecordBase):
    """Schema for creating a financial record."""

    pass


class FinancialRecordUpdate(BaseModel):
    """Schema for updating a financial record."""

    amount: Optional[float] = Field(None, gt=0)
    record_type: Optional[RecordType] = None
    category: Optional[str] = Field(None, min_length=1, max_length=100)
    date: Optional[datetime] = None
    notes: Optional[str] = Field(None, max_length=500)


class FinancialRecordResponse(BaseModel):
    """Schema for financial record response."""

    id: int
    amount: float
    record_type: RecordType
    category: str
    date: datetime
    notes: Optional[str] = None
    user_id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ============== Filter Schemas ==============


class RecordFilter(BaseModel):
    """Schema for filtering records."""

    record_type: Optional[RecordType] = None
    category: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    min_amount: Optional[float] = Field(None, gt=0)
    max_amount: Optional[float] = Field(None, gt=0)


# ============== Summary Schemas ==============


class CategorySummary(BaseModel):
    """Schema for category-wise summary."""

    category: str
    total_amount: float
    record_count: int


class MonthlySummary(BaseModel):
    """Schema for monthly summary."""

    month: str  # Format: YYYY-MM
    total_income: float
    total_expense: float
    net_balance: float


class FinancialSummary(BaseModel):
    """Schema for overall financial summary."""

    total_income: float
    total_expense: float
    current_balance: float
    record_count: int
    category_breakdown: list[CategorySummary]
    monthly_totals: list[MonthlySummary]
    recent_transactions: list[FinancialRecordResponse]

    model_config = {"from_attributes": True}
