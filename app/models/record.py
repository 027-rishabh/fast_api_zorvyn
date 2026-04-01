"""
Financial Record model.

Defines the FinancialRecord table for storing income and expense entries.
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum


from app.core.database import Base


class RecordType(str, enum.Enum):
    """Enum for record type (income or expense)."""

    INCOME = "income"
    EXPENSE = "expense"


class FinancialRecord(Base):
    """
    FinancialRecord model for storing income and expense entries.

    Each record belongs to a user and includes:
    - Amount
    - Type (income/expense)
    - Category
    - Date
    - Notes/description
    """

    __tablename__ = "financial_records"

    id = Column(Integer, primary_key=True, index=True)
    amount = Column(Float, nullable=False)
    record_type = Column(Enum(RecordType), nullable=False, index=True)
    category = Column(String(100), nullable=False, index=True)
    date = Column(DateTime, nullable=False, index=True)
    notes = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Foreign keys
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    # Relationships
    owner = relationship("User", back_populates="records")

    def __repr__(self):
        return f"<FinancialRecord(id={self.id}, type='{self.record_type}', amount={self.amount})>"
