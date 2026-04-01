"""
Summary and Analytics routes.

Endpoints for financial summaries, reports, and insights.
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user, get_current_analyst_or_admin
from app.models.user import User
from app.schemas.record import FinancialSummary
from app.services.summary_service import (
    generate_financial_summary,
    get_income_summary,
    get_expense_summary,
    get_monthly_report,
)

router = APIRouter(prefix="/summary", tags=["Summary & Analytics"])


@router.get("/", response_model=FinancialSummary)
async def get_financial_summary(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get comprehensive financial summary.

    Returns:
    - Total income, expenses, and current balance
    - Category-wise expense breakdown
    - Monthly totals
    - Recent transactions

    Available to all authenticated users.
    """
    return generate_financial_summary(db, current_user.id)


@router.get("/income")
async def get_income_analytics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get income-specific analytics.

    Returns total income and breakdown by category.
    """
    return get_income_summary(db, current_user.id)


@router.get("/expense")
async def get_expense_analytics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get expense-specific analytics.

    Returns total expenses and breakdown by category (sorted by amount).
    """
    return get_expense_summary(db, current_user.id)


@router.get("/monthly-report")
async def get_monthly_analytics(
    year: int = Query(..., ge=2000, le=2100, description="Year for the report"),
    month: int = Query(..., ge=1, le=12, description="Month for the report (1-12)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get detailed monthly report.

    - **year**: Year (2000-2100)
    - **month**: Month (1-12)

    Returns income, expenses, net balance, and transaction count for the month.
    """
    return get_monthly_report(db, current_user.id, year, month)


@router.get("/insights")
async def get_advanced_insights(
    current_user: User = Depends(get_current_analyst_or_admin),
    db: Session = Depends(get_db),
):
    """
    Get advanced financial insights (Analyst/Admin only).

    Provides additional analytics and insights for power users.
    """
    summary = generate_financial_summary(db, current_user.id)

    # Calculate insights
    avg_monthly_income = (
        sum(m.total_income for m in summary.monthly_totals) / len(summary.monthly_totals)
        if summary.monthly_totals
        else 0
    )
    avg_monthly_expense = (
        sum(m.total_expense for m in summary.monthly_totals) / len(summary.monthly_totals)
        if summary.monthly_totals
        else 0
    )

    # Find highest expense category
    top_expense_category = None
    if summary.category_breakdown:
        top_expense_category = max(
            summary.category_breakdown, key=lambda x: x.total_amount
        )

    return {
        "average_monthly_income": avg_monthly_income,
        "average_monthly_expense": avg_monthly_expense,
        "average_monthly_savings": avg_monthly_income - avg_monthly_expense,
        "top_expense_category": (
            {"category": top_expense_category.category, "amount": top_expense_category.total_amount}
            if top_expense_category
            else None
        ),
        "savings_rate": (
            ((avg_monthly_income - avg_monthly_expense) / avg_monthly_income * 100)
            if avg_monthly_income > 0
            else 0
        ),
    }
