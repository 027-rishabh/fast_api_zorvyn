"""
Financial Record routes.

CRUD operations and filtering for financial records.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.record import RecordType
from app.schemas.record import (
    FinancialRecordCreate,
    FinancialRecordUpdate,
    FinancialRecordResponse,
    RecordFilter,
)
from app.services.record_service import (
    create_financial_record,
    get_user_records,
    get_financial_record,
    update_financial_record,
    delete_financial_record,
    filter_user_records,
    get_user_categories,
)
from app.utils.validation import validate_date_range, sanitize_category_name

router = APIRouter(prefix="/records", tags=["Financial Records"])


@router.post("/", response_model=dict)
async def create_record(
    record_data: FinancialRecordCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Create a new financial record.

    - **amount**: Positive amount value
    - **record_type**: 'income' or 'expense'
    - **category**: Category name (e.g., 'Salary', 'Food', 'Rent')
    - **date**: Transaction date
    - **notes**: Optional description

    Returns created record and updated summary.
    """
    result = create_financial_record(db, current_user, record_data)
    return {
        "record": FinancialRecordResponse.model_validate(result["record"]),
        "summary": result["summary"],
    }


@router.get("/", response_model=dict)
async def get_records(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum records to return"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get all financial records for the current user.

    - **skip**: Pagination offset
    - **limit**: Maximum number of records (1-1000)

    Returns paginated records list with total count.
    """
    result = get_user_records(db, current_user, skip=skip, limit=limit)
    # Convert SQLAlchemy models to dicts for JSON serialization
    result["records"] = [
        FinancialRecordResponse.model_validate(r) for r in result["records"]
    ]
    return result


@router.get("/{record_id}", response_model=dict)
async def get_record(
    record_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get a specific financial record by ID.

    Returns the requested record if owned by current user.
    """
    return get_financial_record(db, record_id, current_user)


@router.put("/{record_id}", response_model=dict)
async def update_record(
    record_id: int,
    record_data: FinancialRecordUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Update a financial record.

    Only the record owner can update it.
    Returns updated record and new summary.
    """
    result = update_financial_record(db, record_id, record_data, current_user)
    return {
        "record": FinancialRecordResponse.model_validate(result["record"]),
        "summary": result["summary"],
    }


@router.delete("/{record_id}")
async def delete_record(
    record_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Delete a financial record.

    Only the record owner can delete it.
    Returns success message and updated summary.
    """
    return delete_financial_record(db, record_id, current_user)


@router.get("/filter/advanced", response_model=dict)
async def filter_records_endpoint(
    record_type: Optional[RecordType] = None,
    category: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    min_amount: Optional[float] = Query(None, gt=0),
    max_amount: Optional[float] = Query(None, gt=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Filter records with advanced criteria.

    - **record_type**: Filter by 'income' or 'expense'
    - **category**: Filter by category name
    - **start_date**: Filter from this date
    - **end_date**: Filter until this date
    - **min_amount**: Minimum amount filter
    - **max_amount**: Maximum amount filter

    Returns filtered records list.
    """
    # Validate date range
    try:
        validate_date_range(start_date, end_date)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    # Sanitize category if provided
    if category:
        category = sanitize_category_name(category)
    
    filters = RecordFilter(
        record_type=record_type,
        category=category,
        start_date=start_date,
        end_date=end_date,
        min_amount=min_amount,
        max_amount=max_amount,
    )
    result = filter_user_records(db, current_user, filters)
    # Convert SQLAlchemy models to dicts for JSON serialization
    result["records"] = [
        FinancialRecordResponse.model_validate(r) for r in result["records"]
    ]
    return result


@router.get("/categories/all")
async def get_categories(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get all categories used by the current user.

    Returns list of unique category names.
    """
    return get_user_categories(db, current_user)
