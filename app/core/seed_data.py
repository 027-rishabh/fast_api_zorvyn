"""
Seed data script for initial database population.

This script creates:
- Default roles (Viewer, Analyst, Admin)
- Sample users with different roles
- Sample financial records for testing

Run this script after initial database setup:
    python app/core/seed_data.py
"""

from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import random

from app.core.database import SessionLocal, engine, Base
from app.models.user import User, Role
from app.models.record import FinancialRecord, RecordType
from app.core.security import get_password_hash


def create_roles(db: Session) -> dict:
    """Create default roles if they don't exist."""
    roles_data = [
        {"name": "Viewer", "description": "Can view records and summaries"},
        {"name": "Analyst", "description": "Can view records, filters, and insights"},
        {"name": "Admin", "description": "Full access to all features"},
    ]

    roles = {}
    for role_data in roles_data:
        role = db.query(Role).filter(Role.name == role_data["name"]).first()
        if not role:
            role = Role(**role_data)
            db.add(role)
            db.commit()
            db.refresh(role)
        roles[role_data["name"]] = role
        print(f"Role '{role.name}' ready")

    return roles


def create_sample_users(db: Session, roles: dict) -> dict:
    """Create sample users for testing."""
    users_data = [
        {
            "email": "admin@finance.com",
            "full_name": "Admin User",
            "password": "admin123",
            "role": roles["Admin"],
        },
        {
            "email": "analyst@finance.com",
            "full_name": "Analyst User",
            "password": "analyst123",
            "role": roles["Analyst"],
        },
        {
            "email": "viewer@finance.com",
            "full_name": "Viewer User",
            "password": "viewer123",
            "role": roles["Viewer"],
        },
    ]

    users = {}
    for user_data in users_data:
        existing_user = db.query(User).filter(User.email == user_data["email"]).first()
        if not existing_user:
            user = User(
                email=user_data["email"],
                full_name=user_data["full_name"],
                hashed_password=get_password_hash(user_data["password"]),
                role_id=user_data["role"].id,
                is_active=True,
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            users[user_data["email"]] = user
            print(f"User '{user.email}' ({user.role.name}) created")
        else:
            users[user_data["email"]] = existing_user

    return users


def create_sample_records(db: Session, users: dict) -> int:
    """Create sample financial records for testing."""
    # Get admin user for creating records
    admin_user = users.get("admin@finance.com")
    if not admin_user:
        print("Admin user not found, skipping records creation")
        return 0

    # Sample categories and data
    income_categories = ["Salary", "Freelance", "Investments", "Bonus", "Other Income"]
    expense_categories = [
        "Food",
        "Rent",
        "Utilities",
        "Transportation",
        "Entertainment",
        "Shopping",
        "Healthcare",
        "Education",
        "Other Expense",
    ]

    records_created = 0

    # Create records for the last 6 months
    for i in range(60):
        # Random date within last 6 months
        days_ago = random.randint(0, 180)
        record_date = datetime.utcnow() - timedelta(days=days_ago)

        # Randomly choose income or expense (70% expense, 30% income)
        if random.random() < 0.3:
            record_type = RecordType.INCOME
            category = random.choice(income_categories)
            amount = round(random.uniform(500, 5000), 2)
        else:
            record_type = RecordType.EXPENSE
            category = random.choice(expense_categories)
            amount = round(random.uniform(10, 500), 2)

        # Create record
        record = FinancialRecord(
            user_id=admin_user.id,
            amount=amount,
            record_type=record_type,
            category=category,
            date=record_date,
            notes=f"Sample {record_type.value} record for testing",
        )
        db.add(record)
        records_created += 1

    db.commit()
    print(f"Created {records_created} sample financial records")
    return records_created


def seed_database():
    """Main function to seed the database."""
    print("Starting database seeding...")

    # Create tables
    Base.metadata.create_all(bind=engine)
    print("Database tables created")

    # Create session
    db = SessionLocal()

    try:
        # Create roles
        roles = create_roles(db)

        # Create users
        users = create_sample_users(db, roles)

        # Create sample records
        create_sample_records(db, users)

        print("\n✅ Database seeding completed successfully!")
        print("\n📝 Test Credentials:")
        print("   Admin:   admin@finance.com / admin123")
        print("   Analyst: analyst@finance.com / analyst123")
        print("   Viewer:  viewer@finance.com / viewer123")

    except Exception as e:
        db.rollback()
        print(f"❌ Error seeding database: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
