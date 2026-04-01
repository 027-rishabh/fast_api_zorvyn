"""
Financial Record repository for database operations.

This module encapsulates all database queries related to FinancialRecord model.
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import Optional, List
from datetime import datetime

from app.models.record import FinancialRecord, RecordType


def get_record_by_id(
    db: Session, record_id: int, user_id: Optional[int] = None
) -> Optional[FinancialRecord]:
    """
    Get a financial record by ID.

    Args:
        db: Database session
        record_id: Record ID
        user_id: Optional user ID to filter by owner

    Returns:
        FinancialRecord or None
    """
    query = db.query(FinancialRecord).filter(FinancialRecord.id == record_id)
    if user_id:
        query = query.filter(FinancialRecord.user_id == user_id)
    return query.first()


def get_records_by_user(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 100,
) -> List[FinancialRecord]:
    """Get all records for a user with pagination."""
    return (
        db.query(FinancialRecord)
        .filter(FinancialRecord.user_id == user_id)
        .offset(skip)
        .limit(limit)
        .all()
    )


def create_record(
    db: Session,
    user_id: int,
    amount: float,
    record_type: RecordType,
    category: str,
    date: datetime,
    notes: Optional[str] = None,
) -> FinancialRecord:
    """Create a new financial record."""
    record = FinancialRecord(
        user_id=user_id,
        amount=amount,
        record_type=record_type,
        category=category,
        date=date,
        notes=notes,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def update_record(db: Session, record_id: int, update_data: dict) -> Optional[FinancialRecord]:
    """Update a financial record."""
    record = get_record_by_id(db, record_id)
    if record:
        for key, value in update_data.items():
            if value is not None:
                setattr(record, key, value)
        db.commit()
        db.refresh(record)
    return record


def delete_record(db: Session, record_id: int) -> bool:
    """Delete a financial record."""
    record = get_record_by_id(db, record_id)
    if record:
        db.delete(record)
        db.commit()
        return True
    return False


def filter_records(
    db: Session,
    user_id: int,
    record_type: Optional[RecordType] = None,
    category: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    min_amount: Optional[float] = None,
    max_amount: Optional[float] = None,
) -> List[FinancialRecord]:
    """
    Filter records by various criteria.

    Args:
        db: Database session
        user_id: User ID to filter records
        record_type: Filter by income or expense
        category: Filter by category
        start_date: Filter records from this date
        end_date: Filter records until this date
        min_amount: Minimum amount
        max_amount: Maximum amount

    Returns:
        List of filtered records
    """
    query = db.query(FinancialRecord).filter(FinancialRecord.user_id == user_id)

    if record_type:
        query = query.filter(FinancialRecord.record_type == record_type)

    if category:
        query = query.filter(FinancialRecord.category == category)

    if start_date:
        query = query.filter(FinancialRecord.date >= start_date)

    if end_date:
        query = query.filter(FinancialRecord.date <= end_date)

    if min_amount is not None:
        query = query.filter(FinancialRecord.amount >= min_amount)

    if max_amount is not None:
        query = query.filter(FinancialRecord.amount <= max_amount)

    return query.all()


def get_total_by_type(
    db: Session, user_id: int, record_type: RecordType
) -> float:
    """Get total amount for a specific record type."""
    result = (
        db.query(FinancialRecord)
        .filter(
            and_(
                FinancialRecord.user_id == user_id,
                FinancialRecord.record_type == record_type,
            )
        )
        .all()
    )
    return sum(record.amount for record in result)


def get_total_by_category(
    db: Session, user_id: int, record_type: RecordType
) -> dict:
    """Get total amount grouped by category."""
    records = (
        db.query(FinancialRecord)
        .filter(
            and_(
                FinancialRecord.user_id == user_id,
                FinancialRecord.record_type == record_type,
            )
        )
        .all()
    )

    category_totals = {}
    for record in records:
        if record.category not in category_totals:
            category_totals[record.category] = 0
        category_totals[record.category] += record.amount

    return category_totals


def get_monthly_totals(
    db: Session, user_id: int, months: int = 6
) -> dict:
    """
    Get monthly totals for income and expenses.

    Returns totals for the last N months.
    """
    from datetime import timedelta

    cutoff_date = datetime.utcnow() - timedelta(days=months * 30)

    records = (
        db.query(FinancialRecord)
        .filter(
            and_(
                FinancialRecord.user_id == user_id,
                FinancialRecord.date >= cutoff_date,
            )
        )
        .all()
    )

    monthly_data = {}
    for record in records:
        month_key = record.date.strftime("%Y-%m")
        if month_key not in monthly_data:
            monthly_data[month_key] = {"income": 0, "expense": 0}

        if record.record_type == RecordType.INCOME:
            monthly_data[month_key]["income"] += record.amount
        else:
            monthly_data[month_key]["expense"] += record.amount

    return monthly_data


def get_recent_records(
    db: Session, user_id: int, limit: int = 10
) -> List[FinancialRecord]:
    """Get most recent records for a user."""
    return (
        db.query(FinancialRecord)
        .filter(FinancialRecord.user_id == user_id)
        .order_by(FinancialRecord.date.desc())
        .limit(limit)
        .all()
    )


def get_all_categories(db: Session, user_id: int) -> List[str]:
    """Get all unique categories for a user."""
    results = (
        db.query(FinancialRecord.category)
        .filter(FinancialRecord.user_id == user_id)
        .distinct()
        .all()
    )
    return [r[0] for r in results]
