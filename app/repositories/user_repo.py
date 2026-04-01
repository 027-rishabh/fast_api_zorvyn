"""
User repository for database operations.

This module encapsulates all database queries related to User model.
"""

from sqlalchemy.orm import Session
from typing import Optional, List

from app.models.user import User, Role


def get_role_by_id(db: Session, role_id: int) -> Optional[Role]:
    """Get a role by ID."""
    return db.query(Role).filter(Role.id == role_id).first()


def get_role_by_name(db: Session, name: str) -> Optional[Role]:
    """Get a role by name."""
    return db.query(Role).filter(Role.name == name).first()


def get_all_roles(db: Session) -> List[Role]:
    """Get all roles."""
    return db.query(Role).all()


def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    """Get a user by ID."""
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """Get a user by email."""
    return db.query(User).filter(User.email == email).first()


def get_all_users(db: Session, skip: int = 0, limit: int = 100) -> List[User]:
    """Get all users with pagination."""
    return db.query(User).offset(skip).limit(limit).all()


def create_user(
    db: Session, email: str, full_name: str, hashed_password: str, role_id: int
) -> User:
    """Create a new user."""
    user = User(
        email=email,
        full_name=full_name,
        hashed_password=hashed_password,
        role_id=role_id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def update_user(db: Session, user_id: int, update_data: dict) -> Optional[User]:
    """Update a user's information."""
    user = get_user_by_id(db, user_id)
    if user:
        for key, value in update_data.items():
            if value is not None:
                setattr(user, key, value)
        db.commit()
        db.refresh(user)
    return user


def delete_user(db: Session, user_id: int) -> bool:
    """Delete a user."""
    user = get_user_by_id(db, user_id)
    if user:
        db.delete(user)
        db.commit()
        return True
    return False


def get_users_by_role(db: Session, role_name: str) -> List[User]:
    """Get all users with a specific role."""
    role = get_role_by_name(db, role_name)
    if role:
        return db.query(User).filter(User.role_id == role.id).all()
    return []
