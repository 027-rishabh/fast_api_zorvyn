"""
Financial Record service for business logic operations.

This module contains business logic for financial record operations
including CRUD, filtering, and summaries.
"""

from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from fastapi import HTTPException, status

from app.models.user import User
from app.models.record import RecordType
from app.schemas.record import FinancialRecordCreate, FinancialRecordUpdate, RecordFilter
from app.repositories import record_repo
from app.services.summary_service import generate_financial_summary


def create_financial_record(
    db: Session, user: User, record_data: FinancialRecordCreate
) -> dict:
    """
    Create a new financial record.

    Args:
        db: Database session
        user: Authenticated user
        record_data: Record creation schema

    Returns:
        Created record with summary
    """
    record = record_repo.create_record(
        db=db,
        user_id=user.id,
        amount=record_data.amount,
        record_type=record_data.record_type,
        category=record_data.category,
        date=record_data.date,
        notes=record_data.notes,
    )

    # Generate updated summary
    summary = generate_financial_summary(db, user.id)

    return {"record": record, "summary": summary}


def get_user_records(
    db: Session, user: User, skip: int = 0, limit: int = 100
) -> dict:
    """
    Get all records for a user with pagination.

    Args:
        db: Database session
        user: Authenticated user
        skip: Pagination offset
        limit: Maximum records to return

    Returns:
        Records list with total count and summary
    """
    records = record_repo.get_records_by_user(db, user.id, skip=skip, limit=limit)
    total = len(record_repo.get_records_by_user(db, user.id))

    return {"records": records, "total": total, "skip": skip, "limit": limit}


def get_financial_record(
    db: Session, record_id: int, user: User
) -> dict:
    """
    Get a specific financial record.

    Args:
        db: Database session
        record_id: Record ID
        user: Authenticated user

    Returns:
        Record object

    Raises:
        HTTPException: If record not found or not owned by user
    """
    record = record_repo.get_record_by_id(db, record_id, user_id=user.id)
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Financial record not found",
        )
    return {"record": record}


def update_financial_record(
    db: Session, record_id: int, record_data: FinancialRecordUpdate, user: User
) -> dict:
    """
    Update a financial record.

    Args:
        db: Database session
        record_id: Record ID
        record_data: Update schema
        user: Authenticated user

    Returns:
        Updated record with summary

    Raises:
        HTTPException: If record not found
    """
    # Verify record exists and belongs to user
    existing_record = record_repo.get_record_by_id(db, record_id, user_id=user.id)
    if not existing_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Financial record not found",
        )

    # Update record
    update_data = record_data.model_dump(exclude_unset=True)
    record = record_repo.update_record(db, record_id, update_data)

    # Generate updated summary
    summary = generate_financial_summary(db, user.id)

    return {"record": record, "summary": summary}


def delete_financial_record(db: Session, record_id: int, user: User) -> dict:
    """
    Delete a financial record.

    Args:
        db: Database session
        record_id: Record ID
        user: Authenticated user

    Returns:
        Success message with summary

    Raises:
        HTTPException: If record not found
    """
    # Verify record exists and belongs to user
    existing_record = record_repo.get_record_by_id(db, record_id, user_id=user.id)
    if not existing_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Financial record not found",
        )

    # Delete record
    record_repo.delete_record(db, record_id)

    # Generate updated summary
    summary = generate_financial_summary(db, user.id)

    return {"message": "Record deleted successfully", "summary": summary}


def filter_user_records(db: Session, user: User, filters: RecordFilter) -> dict:
    """
    Filter records based on criteria.

    Args:
        db: Database session
        user: Authenticated user
        filters: Filter criteria

    Returns:
        Filtered records list
    """
    records = record_repo.filter_records(
        db=db,
        user_id=user.id,
        record_type=filters.record_type,
        category=filters.category,
        start_date=filters.start_date,
        end_date=filters.end_date,
        min_amount=filters.min_amount,
        max_amount=filters.max_amount,
    )

    return {"records": records, "count": len(records)}


def get_user_categories(db: Session, user: User) -> dict:
    """
    Get all categories used by a user.

    Args:
        db: Database session
        user: Authenticated user

    Returns:
        List of categories
    """
    categories = record_repo.get_all_categories(db, user.id)
    return {"categories": categories}
