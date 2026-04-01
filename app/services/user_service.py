"""
User service for business logic operations.

This module contains business logic for user operations including
authentication, registration, and user management.
"""

from sqlalchemy.orm import Session
from typing import Optional, List
from fastapi import HTTPException, status

from app.models.user import User, Role
from app.schemas.user import UserCreate, UserUpdate
from app.core.security import get_password_hash, verify_password, create_access_token
from app.repositories import user_repo


def authenticate_user(db: Session, email: str, password: str) -> Optional[User]:
    """
    Authenticate a user with email and password.

    Args:
        db: Database session
        email: User email
        password: Plain text password

    Returns:
        User if authentication successful, None otherwise
    """
    user = user_repo.get_user_by_email(db, email)
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user


def create_user_token(db: Session, user: User) -> str:
    """
    Create JWT access token for authenticated user.

    Args:
        db: Database session
        user: Authenticated user

    Returns:
        str: JWT access token
    """
    access_token = create_access_token(data={"sub": user.email})
    return access_token


def register_user(db: Session, user_data: UserCreate) -> User:
    """
    Register a new user.

    Args:
        db: Database session
        user_data: User creation schema

    Returns:
        User: Created user object

    Raises:
        HTTPException: If email already exists
    """
    # Check if email already exists
    existing_user = user_repo.get_user_by_email(db, user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    # Get role (default to Viewer if not specified)
    role_id = user_data.role_id
    if role_id:
        role = user_repo.get_role_by_id(db, role_id)
        if not role:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid role ID",
            )
    else:
        # Default to Viewer role
        role = user_repo.get_role_by_name(db, "Viewer")
        if not role:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Default role not found. Please seed the database.",
            )
        role_id = role.id

    # Create user with hashed password
    hashed_password = get_password_hash(user_data.password)
    user = user_repo.create_user(
        db=db,
        email=user_data.email,
        full_name=user_data.full_name,
        hashed_password=hashed_password,
        role_id=role_id,
    )

    return user


def get_user_with_details(db: Session, user_id: int) -> Optional[User]:
    """
    Get user with role details.

    Args:
        db: Database session
        user_id: User ID

    Returns:
        User object with role loaded
    """
    user = user_repo.get_user_by_id(db, user_id)
    if user:
        # Ensure role is loaded
        db.refresh(user)
    return user


def update_user(
    db: Session, user_id: int, user_data: UserUpdate, current_user: User
) -> Optional[User]:
    """
    Update user information.

    Args:
        db: Database session
        user_id: User ID to update
        user_data: Update schema
        current_user: User performing the update

    Returns:
        Updated user object

    Raises:
        HTTPException: If email already exists or insufficient permissions
    """
    # Check permissions
    if current_user.id != user_id and current_user.role.name != "Admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this user",
        )

    # Check email uniqueness if changing email
    if user_data.email:
        existing_user = user_repo.get_user_by_email(db, user_data.email)
        if existing_user and existing_user.id != user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered",
            )

    # Hash password if provided
    update_data = user_data.model_dump(exclude_unset=True)
    if "password" in update_data and update_data["password"]:
        update_data["hashed_password"] = get_password_hash(update_data.pop("password"))

    return user_repo.update_user(db, user_id, update_data)


def delete_user(db: Session, user_id: int, current_user: User) -> bool:
    """
    Delete a user.

    Args:
        db: Database session
        user_id: User ID to delete
        current_user: User performing the delete

    Returns:
        bool: True if deleted successfully

    Raises:
        HTTPException: If insufficient permissions
    """
    # Only admins can delete users
    if current_user.role.name != "Admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required to delete users",
        )

    # Prevent self-deletion
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete your own account",
        )

    return user_repo.delete_user(db, user_id)


def get_all_users_service(db: Session, skip: int = 0, limit: int = 100) -> List[User]:
    """
    Get all users with pagination.

    Args:
        db: Database session
        skip: Number of records to skip
        limit: Maximum number of records

    Returns:
        List of users

    Raises:
        HTTPException: If not admin
    """
    return user_repo.get_all_users(db, skip=skip, limit=limit)


def get_all_roles_service(db: Session) -> List[Role]:
    """Get all available roles."""
    return user_repo.get_all_roles(db)
