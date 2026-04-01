"""
Summary service for financial analytics and reporting.

This module contains business logic for generating financial summaries,
category breakdowns, and monthly totals.
"""

from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.models.record import RecordType
from app.schemas.record import CategorySummary, MonthlySummary, FinancialSummary
from app.repositories import record_repo


def generate_financial_summary(db: Session, user_id: int) -> FinancialSummary:
    """
    Generate comprehensive financial summary for a user.

    Args:
        db: Database session
        user_id: User ID

    Returns:
        FinancialSummary with all analytics data
    """
    # Calculate totals
    total_income = record_repo.get_total_by_type(db, user_id, RecordType.INCOME)
    total_expense = record_repo.get_total_by_type(db, user_id, RecordType.EXPENSE)
    current_balance = total_income - total_expense

    # Get category breakdown for expenses
    expense_categories = record_repo.get_total_by_category(
        db, user_id, RecordType.EXPENSE
    )
    category_breakdown = [
        CategorySummary(
            category=category,
            total_amount=amount,
            record_count=0,  # Could be enhanced to count records per category
        )
        for category, amount in expense_categories.items()
    ]

    # Get monthly totals
    monthly_data = record_repo.get_monthly_totals(db, user_id)
    monthly_totals = [
        MonthlySummary(
            month=month,
            total_income=data["income"],
            total_expense=data["expense"],
            net_balance=data["income"] - data["expense"],
        )
        for month, data in sorted(monthly_data.items())
    ]

    # Get recent transactions
    recent_records = record_repo.get_recent_records(db, user_id)

    # Get total record count
    all_records = record_repo.get_records_by_user(db, user_id, limit=10000)
    record_count = len(all_records)

    return FinancialSummary(
        total_income=total_income,
        total_expense=total_expense,
        current_balance=current_balance,
        record_count=record_count,
        category_breakdown=category_breakdown,
        monthly_totals=monthly_totals,
        recent_transactions=recent_records,
    )


def get_income_summary(db: Session, user_id: int) -> dict:
    """
    Get income-specific summary.

    Args:
        db: Database session
        user_id: User ID

    Returns:
        Income summary data
    """
    total_income = record_repo.get_total_by_type(db, user_id, RecordType.INCOME)
    income_categories = record_repo.get_total_by_category(
        db, user_id, RecordType.INCOME
    )

    category_breakdown = [
        CategorySummary(category=cat, total_amount=amt, record_count=0)
        for cat, amt in income_categories.items()
    ]

    return {
        "total_income": total_income,
        "category_breakdown": category_breakdown,
    }


def get_expense_summary(db: Session, user_id: int) -> dict:
    """
    Get expense-specific summary.

    Args:
        db: Database session
        user_id: User ID

    Returns:
        Expense summary data
    """
    total_expense = record_repo.get_total_by_type(db, user_id, RecordType.EXPENSE)
    expense_categories = record_repo.get_total_by_category(
        db, user_id, RecordType.EXPENSE
    )

    category_breakdown = [
        CategorySummary(category=cat, total_amount=amt, record_count=0)
        for cat, amt in sorted(expense_categories.items(), key=lambda x: x[1], reverse=True)
    ]

    return {
        "total_expense": total_expense,
        "category_breakdown": category_breakdown,
    }


def get_monthly_report(db: Session, user_id: int, year: int, month: int) -> dict:
    """
    Get detailed monthly report for a specific month.

    Args:
        db: Database session
        user_id: User ID
        year: Year (e.g., 2024)
        month: Month (1-12)

    Returns:
        Monthly report data
    """
    from datetime import timedelta

    # Calculate date range for the month
    start_date = datetime(year, month, 1)
    if month == 12:
        end_date = datetime(year + 1, 1, 1)
    else:
        end_date = datetime(year, month + 1, 1)

    # Get records for the month
    records = record_repo.filter_records(
        db, user_id, start_date=start_date, end_date=end_date
    )

    # Calculate totals
    income = sum(r.amount for r in records if r.record_type == RecordType.INCOME)
    expense = sum(r.amount for r in records if r.record_type == RecordType.EXPENSE)

    return {
        "month": f"{year}-{month:02d}",
        "total_income": income,
        "total_expense": expense,
        "net_balance": income - expense,
        "transaction_count": len(records),
    }
