"""
Authentication routes for login and token management.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import create_access_token
from app.services.user_service import register_user, get_user_with_details, authenticate_user
from app.schemas.user import UserCreate, Token, UserResponse

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    """
    OAuth2 compatible token login.

    - **email**: User email (username in OAuth2 form)
    - **password**: User password

    Returns access token and user information.
    """
    # Authenticate user
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user",
        )

    # Create access token
    access_token = create_access_token(data={"sub": user.email})

    # Get user details with role
    user_details = get_user_with_details(db, user.id)

    return Token(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse.model_validate(user_details),
    )


@router.post("/register", response_model=UserResponse)
async def register(
    user_data: UserCreate,
    db: Session = Depends(get_db),
):
    """
    Register a new user.

    - **email**: Valid email address
    - **full_name**: User's full name
    - **password**: Password (min 6 characters)
    - **role_id**: Optional role ID (defaults to Viewer)

    Returns created user information.
    """
    user = register_user(db, user_data)
    user_details = get_user_with_details(db, user.id)
    return UserResponse.model_validate(user_details)
