# Finance Backend API

A comprehensive Python-based finance tracking system built with FastAPI, featuring role-based access control, financial record management, and analytics.

## 🚀 Features

- **Financial Records Management** - CRUD operations for income and expenses
- **Summary & Analytics** - Financial summaries, category breakdowns, monthly reports
- **User & Role Handling** - Three roles: Viewer, Analyst, and Admin
- **JWT Authentication** - Secure token-based authentication
- **Advanced Filtering** - Filter records by date, category, amount, and type
- **Layered Architecture** - Clean separation of concerns (Routes → Services → Repositories)
- **Database Migrations** - Alembic-powered schema migrations
- **Auto-generated API Docs** - Interactive Swagger UI and ReDoc

## 📋 Tech Stack

| Layer | Technology |
|-------|-----------|
| **Framework** | FastAPI 0.109 |
| **Database** | SQLite (dev) / PostgreSQL (prod) |
| **ORM** | SQLAlchemy 2.0 |
| **Validation** | Pydantic 2.5 |
| **Authentication** | JWT (python-jose) |
| **Migrations** | Alembic |
| **Server** | Uvicorn (ASGI) |

## 🏗️ Project Structure

```
finance_backend/
├── app/
│   ├── core/              # Configuration, database, security
│   │   ├── config.py      # Application settings
│   │   ├── database.py    # Database connection
│   │   ├── security.py    # Auth & password hashing
│   │   └── seed_data.py   # Database seeding script
│   ├── models/            # SQLAlchemy database models
│   │   ├── user.py        # User and Role models
│   │   └── record.py      # FinancialRecord model
│   ├── schemas/           # Pydantic validation schemas
│   │   ├── user.py        # User schemas
│   │   └── record.py      # Record and summary schemas
│   ├── repositories/      # Data access layer
│   │   ├── user_repo.py   # User database operations
│   │   └── record_repo.py # Record database operations
│   ├── services/          # Business logic layer
│   │   ├── user_service.py    # User business logic
│   │   ├── record_service.py  # Record business logic
│   │   └── summary_service.py # Analytics logic
│   ├── routes/            # API endpoints
│   │   ├── auth.py        # Authentication routes
│   │   ├── users.py       # User management routes
│   │   ├── records.py     # Financial record routes
│   │   └── summary.py     # Analytics routes
│   ├── utils/             # Helper functions
│   │   └── validation.py  # Custom validators
│   └── main.py            # Application entry point
├── alembic/               # Database migrations
├── requirements.txt       # Python dependencies
├── alembic.ini           # Alembic configuration
└── README.md             # This file
```

## 🛠️ Installation

### 1. Clone and Setup

```bash
cd finance_backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file in the project root:

```env
# Database
DATABASE_URL=sqlite:///./finance.db

# Security (CHANGE IN PRODUCTION!)
SECRET_KEY=your-secret-key-here-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Environment
ENVIRONMENT=development

# API
API_V1_PREFIX=/api/v1
```

### 3. Initialize Database

```bash
# Run database migrations
alembic upgrade head

# Seed database with sample data
python app/core/seed_data.py
```

### 4. Run the Application

```bash
# Start the development server
uvicorn app.main:app --reload

# Server will be available at: http://localhost:8000
# API Docs: http://localhost:8000/docs
# ReDoc: http://localhost:8000/redoc
```

## 🔐 Test Credentials

After running the seed script, use these credentials:

| Role | Email | Password | Permissions |
|------|-------|----------|-------------|
| **Admin** | admin@finance.com | admin123 | Full access |
| **Analyst** | analyst@finance.com | analyst123 | View + Analytics |
| **Viewer** | viewer@finance.com | viewer123 | View only |

## 📚 API Documentation

### Authentication

#### Login
```bash
POST /api/v1/auth/login
Content-Type: application/x-www-form-urlencoded

email: admin@finance.com
password: admin123
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "email": "admin@finance.com",
    "full_name": "Admin User",
    "role": {"name": "Admin"}
  }
}
```

#### Register
```bash
POST /api/v1/auth/register
Content-Type: application/json

{
  "email": "newuser@example.com",
  "full_name": "New User",
  "password": "securepassword123"
}
```

### Financial Records

All record endpoints require authentication. Include the token in the `Authorization` header:

```
Authorization: Bearer <your_token>
```

#### Create Record
```bash
POST /api/v1/records/
Content-Type: application/json

{
  "amount": 1500.00,
  "record_type": "income",
  "category": "Salary",
  "date": "2024-04-01T10:00:00",
  "notes": "Monthly salary"
}
```

#### Get All Records
```bash
GET /api/v1/records/?skip=0&limit=100
```

#### Get Record by ID
```bash
GET /api/v1/records/{record_id}
```

#### Update Record
```bash
PUT /api/v1/records/{record_id}
Content-Type: application/json

{
  "amount": 2000.00,
  "notes": "Updated salary with bonus"
}
```

#### Delete Record
```bash
DELETE /api/v1/records/{record_id}
```

#### Filter Records
```bash
GET /api/v1/records/filter/advanced?record_type=expense&category=Food&start_date=2024-01-01&end_date=2024-04-01
```

### Summary & Analytics

#### Get Financial Summary
```bash
GET /api/v1/summary/
```

**Response:**
```json
{
  "total_income": 15000.00,
  "total_expense": 8500.00,
  "current_balance": 6500.00,
  "record_count": 45,
  "category_breakdown": [
    {"category": "Food", "total_amount": 1200.00, "record_count": 0},
    {"category": "Rent", "total_amount": 3000.00, "record_count": 0}
  ],
  "monthly_totals": [...],
  "recent_transactions": [...]
}
```

#### Get Income Analytics
```bash
GET /api/v1/summary/income
```

#### Get Expense Analytics
```bash
GET /api/v1/summary/expense
```

#### Get Monthly Report
```bash
GET /api/v1/summary/monthly-report?year=2024&month=4
```

#### Get Advanced Insights (Analyst/Admin only)
```bash
GET /api/v1/summary/insights
```

### User Management (Admin only)

#### Get All Users
```bash
GET /api/v1/users/
```

#### Get Current User
```bash
GET /api/v1/users/me
```

#### Update User
```bash
PUT /api/v1/users/{user_id}
Content-Type: application/json

{
  "full_name": "Updated Name",
  "is_active": true
}
```

#### Delete User
```bash
DELETE /api/v1/users/{user_id}
```

## 🎭 Role-Based Access Control

| Endpoint | Viewer | Analyst | Admin |
|----------|--------|---------|-------|
| `GET /records` | ✅ | ✅ | ✅ |
| `POST /records` | ❌ | ❌ | ✅ |
| `PUT /records` | ❌ | ❌ | ✅ |
| `DELETE /records` | ❌ | ❌ | ✅ |
| `GET /summary` | ✅ | ✅ | ✅ |
| `GET /summary/insights` | ❌ | ✅ | ✅ |
| `GET /users` | ❌ | ❌ | ✅ |
| `POST /users` | ❌ | ❌ | ✅ |

## 🗄️ Database Migration

### Using Alembic

```bash
# Create a new migration
alembic revision --autogenerate -m "Description of changes"

# Apply migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1

# Check current migration
alembic current

# View migration history
alembic history
```

## 🔄 Migrating to PostgreSQL

This project uses SQLite by default for simplicity. To migrate to PostgreSQL for production:

### 1. Install PostgreSQL Adapter

```bash
pip install psycopg2-binary
```

### 2. Update Environment Configuration

```env
# .env
DATABASE_URL=postgresql://username:password@localhost:5432/finance_db
```

### 3. Create PostgreSQL Database

```bash
# Connect to PostgreSQL
psql -U postgres

# Create database
CREATE DATABASE finance_db;
\q
```

### 4. Run Migrations

```bash
alembic upgrade head
python app/core/seed_data.py
```

### 5. Update CORS for Production

In `app/main.py`, update the CORS middleware:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],  # Specific domain
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)
```

See `docs/POSTGRES_MIGRATION.md` for detailed migration guide.

## 🧪 Testing

```bash
# Install test dependencies
pip install pytest httpx

# Run tests (when tests are added)
pytest

# Run with coverage
pytest --cov=app
```

## 📝 Example Usage

### Python Client Example

```python
import requests

# Login
response = requests.post(
    "http://localhost:8000/api/v1/auth/login",
    data={
        "username": "admin@finance.com",
        "password": "admin123"
    }
)
token = response.json()["access_token"]

# Create a record
headers = {"Authorization": f"Bearer {token}"}
record_data = {
    "amount": 5000.00,
    "record_type": "income",
    "category": "Freelance",
    "date": "2024-04-02T10:00:00",
    "notes": "Website project"
}

response = requests.post(
    "http://localhost:8000/api/v1/records/",
    json=record_data,
    headers=headers
)
print(response.json())

# Get summary
response = requests.get(
    "http://localhost:8000/api/v1/summary/",
    headers=headers
)
print(response.json())
```

### cURL Example

```bash
# Login
TOKEN=$(curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -d "username=admin@finance.com&password=admin123" \
  | jq -r '.access_token')

# Get records
curl -X GET "http://localhost:8000/api/v1/records/" \
  -H "Authorization: Bearer $TOKEN"
```

## 🔒 Security Best Practices

1. **Change SECRET_KEY** - Generate a strong random key for production
2. **Use HTTPS** - Always use HTTPS in production
3. **Environment Variables** - Never commit `.env` file
4. **Password Policy** - Enforce strong passwords
5. **Rate Limiting** - Add rate limiting for production (not included)
6. **Input Validation** - All inputs are validated via Pydantic

## 🚀 Deployment

### Using Uvicorn (Production)

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Using Gunicorn with Uvicorn Workers

```bash
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker
```

### Docker (Optional)

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 📄 License

This project is created for educational/assessment purposes.

## 👤 Author

**Rishabh Singh**
- Email: rs2198908@gmail.com
- Project: Python Based Finance System Backend

## 📅 Submission Details

- **Deadline:** Mon, 06 Apr, 2026, 10:00 pm
- **Role:** Python Developer Intern
- **Company:** Zorvyn FinTech Pvt. Ltd.

---

**Built with FastAPI** - Modern, fast, and production-ready Python web framework.
