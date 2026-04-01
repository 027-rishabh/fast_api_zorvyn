# Finance Backend - Quick Start Guide

## 🚀 Get Started in 5 Minutes

### 1. Navigate to Project
```bash
cd finance_backend
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Initialize Database
```bash
# This creates tables and seeds sample data
python app/core/seed_data.py
```

### 5. Start Server
```bash
uvicorn app.main:app --reload
```

Visit: http://localhost:8000/docs

## 🔑 Test Credentials

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@finance.com | admin123 |
| Analyst | analyst@finance.com | analyst123 |
| Viewer | viewer@finance.com | viewer123 |

## 📝 Quick API Test

```bash
# Login
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -d "username=admin@finance.com&password=admin123"

# Get records (use token from login)
curl -X GET "http://localhost:8000/api/v1/records/" \
  -H "Authorization: Bearer YOUR_TOKEN"

# Get summary
curl -X GET "http://localhost:8000/api/v1/summary/" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## 📚 Full Documentation

- **README.md** - Complete API documentation
- **docs/POSTGRES_MIGRATION.md** - PostgreSQL migration guide
- **http://localhost:8000/docs** - Interactive API docs (Swagger)
- **http://localhost:8000/redoc** - API documentation (ReDoc)
