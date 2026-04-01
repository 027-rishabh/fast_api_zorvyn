# PostgreSQL Migration Guide

This guide provides step-by-step instructions for migrating the Finance Backend from SQLite to PostgreSQL for production deployment.

## Why Migrate to PostgreSQL?

| Feature | SQLite | PostgreSQL |
|---------|--------|------------|
| **Concurrency** | Limited (file-level locking) | Excellent (row-level locking) |
| **Performance** | Good for small datasets | Excellent for large datasets |
| **Scalability** | Limited | Highly scalable |
| **Features** | Basic SQL | Advanced SQL, JSON support, full-text search |
| **Production Ready** | Development only | Production grade |

## Prerequisites

- PostgreSQL 14+ installed
- Python 3.11+
- pip package manager

## Step 1: Install PostgreSQL Adapter

```bash
# Install psycopg2 (PostgreSQL adapter for Python)
pip install psycopg2-binary

# Or for production (requires libpq-dev)
pip install psycopg2
```

## Step 2: Create PostgreSQL Database

### Option A: Using psql CLI

```bash
# Connect to PostgreSQL
psql -U postgres

# Create database and user
CREATE DATABASE finance_db;
CREATE USER finance_user WITH PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE finance_db TO finance_user;
\q
```

### Option B: Using pgAdmin or GUI Tool

1. Open pgAdmin
2. Right-click on "Databases" → "Create" → "Database"
3. Name: `finance_db`
4. Owner: `postgres` (or your user)
5. Click "Save"

## Step 3: Update Configuration

### Update .env File

```env
# Database - PostgreSQL
DATABASE_URL=postgresql://finance_user:your_secure_password@localhost:5432/finance_db

# Security
SECRET_KEY=generate-a-new-secure-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Environment
ENVIRONMENT=production

# API
API_V1_PREFIX=/api/v1
```

### Generate Secure SECRET_KEY

```python
# Run this in Python to generate a secure key
import secrets
print(secrets.token_urlsafe(32))
```

## Step 4: Update Database Connection (if needed)

The current `app/core/database.py` already supports PostgreSQL. No changes needed, but verify:

```python
# app/core/database.py

# Remove SQLite-specific arguments for PostgreSQL
connect_args = {}
if settings.database_url.startswith("sqlite"):
    connect_args["check_same_thread"] = False

engine = create_engine(
    settings.database_url,
    echo=settings.environment == "development",
    connect_args=connect_args,  # Empty dict for PostgreSQL
)
```

## Step 5: Run Migrations

```bash
# Apply all migrations to PostgreSQL
alembic upgrade head

# Verify migration
alembic current
# Should output: initial_schema (head)
```

## Step 6: Seed Database

```bash
# Populate database with initial data
python app/core/seed_data.py
```

## Step 7: Update CORS for Production

Edit `app/main.py`:

```python
# Before (development)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# After (production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://yourdomain.com",
        "https://www.yourdomain.com",
        "https://api.yourdomain.com",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)
```

## Step 8: Test the Connection

```bash
# Start the application
uvicorn app.main:app --host 0.0.0.0 --port 8000

# Test health endpoint
curl http://localhost:8000/health

# Test login
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -d "username=admin@finance.com&password=admin123"
```

## Step 9: Verify Database

```bash
# Connect to PostgreSQL
psql -U finance_user -d finance_db

# Check tables
\dt

# Check records count
SELECT COUNT(*) FROM financial_records;
SELECT COUNT(*) FROM users;
SELECT COUNT(*) FROM roles;

# Exit
\q
```

## Migration Checklist

- [ ] PostgreSQL installed and running
- [ ] Database and user created
- [ ] `.env` file updated with PostgreSQL URL
- [ ] `psycopg2` installed
- [ ] Migrations applied (`alembic upgrade head`)
- [ ] Database seeded
- [ ] CORS configured for production
- [ ] SECRET_KEY changed to secure value
- [ ] Application tested and working
- [ ] Backup strategy in place

## Production Deployment Considerations

### 1. Connection Pooling

For high-traffic applications, configure connection pooling:

```python
from sqlalchemy.pool import QueuePool

engine = create_engine(
    settings.database_url,
    poolclass=QueuePool,
    pool_size=20,
    max_overflow=40,
    pool_recycle=3600,
    pool_pre_ping=True,
)
```

### 2. Environment-Specific Settings

Create separate `.env` files:

```bash
.env.development    # Local development
.env.staging        # Staging server
.env.production     # Production server
```

### 3. Database Backup

```bash
# Backup PostgreSQL database
pg_dump -U finance_user finance_db > backup_$(date +%Y%m%d).sql

# Restore from backup
psql -U finance_user finance_db < backup_20240402.sql
```

### 4. Monitoring

Add database monitoring:

```python
# Add to app/core/database.py
from sqlalchemy import event

@event.listens_for(engine, "connect")
def connect(dbapi_connection, connection_record):
    connection_record.info["pid"] = os.getpid()

@event.listens_for(engine, "checkout")
def checkout(dbapi_connection, connection_record, connection_proxy):
    pid = os.getpid()
    if connection_record.info["pid"] != pid:
        raise Exception("Connection check failed")
```

## Troubleshooting

### Error: psycopg2 not found

```bash
# Solution
pip install psycopg2-binary
```

### Error: Database does not exist

```bash
# Solution
psql -U postgres
CREATE DATABASE finance_db;
```

### Error: Authentication failed

```bash
# Solution - Reset password
psql -U postgres
ALTER USER finance_user WITH PASSWORD 'new_password';
```

### Error: Connection refused

```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Start if needed
sudo systemctl start postgresql
```

## Rollback to SQLite

If you need to rollback to SQLite:

```bash
# Update .env
DATABASE_URL=sqlite:///./finance.db

# Run migrations
alembic upgrade head

# Seed database
python app/core/seed_data.py
```

## Performance Optimization

### 1. Add Indexes

The initial migration already includes indexes on frequently queried columns:

- `users.email`
- `financial_records.user_id`
- `financial_records.record_type`
- `financial_records.category`
- `financial_records.date`

### 2. Analyze Query Performance

```sql
-- Enable query logging in PostgreSQL
ALTER SYSTEM SET log_min_duration_statement = 1000;
SELECT pg_reload_conf();

-- Analyze slow queries
EXPLAIN ANALYZE SELECT * FROM financial_records WHERE user_id = 1;
```

### 3. Vacuum and Analyze

```sql
-- Run periodically to maintain performance
VACUUM ANALYZE;
```

## Next Steps

1. Set up automated backups
2. Configure monitoring (Prometheus, Grafana)
3. Set up log aggregation
4. Implement rate limiting
5. Add caching layer (Redis) if needed
6. Configure load balancer for high availability

---

**Need Help?**

- PostgreSQL Documentation: https://www.postgresql.org/docs/
- SQLAlchemy Documentation: https://docs.sqlalchemy.org/
- Alembic Documentation: https://alembic.sqlalchemy.org/
