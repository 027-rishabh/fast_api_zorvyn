"""
Custom validation utilities.

Additional validation functions for business logic.
"""

from datetime import datetime
from typing import Optional


def validate_date_range(
    start_date: Optional[datetime], end_date: Optional[datetime]
) -> bool:
    """
    Validate that start_date is before end_date.

    Args:
        start_date: Start of date range
        end_date: End of date range

    Returns:
        bool: True if valid range

    Raises:
        ValueError: If start_date is after end_date
    """
    if start_date and end_date and start_date > end_date:
        raise ValueError("start_date must be before end_date")
    return True


def validate_positive_amount(amount: float) -> bool:
    """
    Validate that amount is positive.

    Args:
        amount: Amount to validate

    Returns:
        bool: True if positive

    Raises:
        ValueError: If amount is not positive
    """
    if amount <= 0:
        raise ValueError("Amount must be positive")
    return True


def sanitize_category_name(category: str) -> str:
    """
    Sanitize and normalize category name.

    Args:
        category: Raw category name

    Returns:
        str: Sanitized category name (title case, trimmed)
    """
    return category.strip().title()


def is_valid_category_name(category: str) -> bool:
    """
    Check if category name is valid.

    Args:
        category: Category name to validate

    Returns:
        bool: True if valid
    """
    if not category or len(category.strip()) == 0:
        return False
    if len(category) > 100:
        return False
    return True
