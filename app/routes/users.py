"""
User management routes.

Admin-only endpoints for user management.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.core.security import get_current_user, get_current_admin_user
from app.models.user import User
from app.schemas.user import UserResponse, UserUpdate, UserCreate, RoleResponse
from app.services.user_service import (
    get_all_users_service,
    update_user,
    delete_user,
    get_user_with_details,
    get_all_roles_service,
    register_user,
)

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/", response_model=List[UserResponse])
async def get_all_users(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db),
):
    """
    Get all users (Admin only).

    - **skip**: Number of records to skip for pagination
    - **limit**: Maximum number of records to return

    Requires Admin role.
    """
    users = get_all_users_service(db, skip=skip, limit=limit)
    return [UserResponse.model_validate(user) for user in users]


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    user_data: UserCreate,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db),
):
    """
    Create a new user (Admin only).

    - **email**: Valid email address
    - **full_name**: User's full name
    - **password**: Password (min 6 characters)
    - **role_id**: Optional role ID (defaults to Viewer)

    Requires Admin role.
    """
    user = register_user(db, user_data)
    user_details = get_user_with_details(db, user.id)
    return UserResponse.model_validate(user_details)


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get current authenticated user information.

    Returns the profile of the currently logged-in user.
    """
    user_details = get_user_with_details(db, current_user.id)
    return UserResponse.model_validate(user_details)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get a specific user by ID.

    Users can view their own profile. Admins can view any user.
    """
    # Check permissions
    if current_user.id != user_id and current_user.role.name != "Admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this user",
        )

    user_details = get_user_with_details(db, user_id)
    if not user_details:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    return UserResponse.model_validate(user_details)


@router.put("/{user_id}", response_model=UserResponse)
async def update_user_endpoint(
    user_id: int,
    user_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Update user information.

    Users can update their own profile. Admins can update any user.
    """
    user = update_user(db, user_id, user_data, current_user)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return UserResponse.model_validate(user)


@router.delete("/{user_id}")
async def delete_user_endpoint(
    user_id: int,
    current_user: User = Depends(get_current_admin_user),
    db: Session = Depends(get_db),
):
    """
    Delete a user (Admin only).

    Admins cannot delete their own account.
    """
    success = delete_user(db, user_id, current_user)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return {"message": "User deleted successfully"}


@router.get("/roles/all", response_model=List[RoleResponse])
async def get_all_roles(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get all available roles.

    Available to all authenticated users.
    """
    roles = get_all_roles_service(db)
    return [RoleResponse.model_validate(role) for role in roles]
