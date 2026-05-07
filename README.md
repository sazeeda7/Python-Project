# Backend Developer Technical Assessment - Data Pipeline

A data pipeline with 3 Docker services:
- **Flask API** - Mock customer data server (port 5000)
- **FastAPI** - Data ingestion pipeline (port 8000)
- **PostgreSQL** - Data storage (port 5432)

## Flow
```
Flask (JSON) → FastAPI (Ingest) → PostgreSQL → API Response
```

## Prerequisites

- Docker Desktop (running)
- Python 3.10+
- Git
- docker-compose

## Project Structure

```
project-root/
├── docker-compose.yml
├── README.md
├── mock-server/
│   ├── app.py
│   ├── data/
│   │   └── customers.json
│   ├── Dockerfile
│   └── requirements.txt
└── pipeline-service/
    ├── main.py
    ├── database.py
    ├── models/
    │   └── customer.py
    ├── services/
    │   └── ingestion.py
    ├── Dockerfile
    └── requirements.txt
```

## Quick Start

### 1. Start All Services

```bash
docker-compose up -d
```

### 2. Wait for Services to be Ready

All services have healthchecks. Wait about 10-15 seconds for all services to be healthy.

```bash
docker-compose ps
```

### 3. Test the APIs

#### Test Flask Mock Server

```bash
# Health check
curl http://localhost:5000/api/health

# Get paginated customers
curl http://localhost:5000/api/customers?page=1&limit=5

# Get single customer
curl http://localhost:5000/api/customers/CUST001
```

#### Ingest Data

```bash
# Trigger data ingestion from Flask to PostgreSQL
curl -X POST http://localhost:8000/api/ingest
```

**Expected Response:**
```json
{
  "status": "success",
  "records_processed": 20
}
```

#### Test FastAPI Endpoints

```bash
# Get paginated customers from database
curl http://localhost:8000/api/customers?page=1&limit=5

# Get single customer from database
curl http://localhost:8000/api/customers/CUST001
```

## API Documentation

### Flask Mock Server (Port 5000)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/health` | GET | Health check |
| `/api/customers` | GET | Paginated list (page, limit params) |
| `/api/customers/{id}` | GET | Single customer |

**Response Format (List):**
```json
{
  "data": [...],
  "total": 20,
  "page": 1,
  "limit": 10
}
```

### FastAPI Pipeline Service (Port 8000)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | API info |
| `/api/ingest` | POST | Ingest data from Flask into PostgreSQL |
| `/api/customers` | GET | Paginated list from database |
| `/api/customers/{id}` | GET | Single customer from database |

**Ingest Response:**
```json
{
  "status": "success",
  "records_processed": 20
}
```

## Database Schema

**Table: `customers`**

| Column | Type | Constraints |
|--------|------|-------------|
| customer_id | VARCHAR(50) | PRIMARY KEY |
| first_name | VARCHAR(100) | NOT NULL |
| last_name | VARCHAR(100) | NOT NULL |
| email | VARCHAR(255) | NOT NULL |
| phone | VARCHAR(20) | - |
| address | TEXT | - |
| date_of_birth | DATE | - |
| account_balance | DECIMAL(15,2) | - |
| created_at | TIMESTAMP | - |

## Environment Variables

### Pipeline Service
- `DATABASE_URL`: PostgreSQL connection string (default: `postgresql://postgres:password@postgres:5432/customer_db`)

## Stopping Services

```bash
# Stop all services
docker-compose down

# Stop and remove volumes (clears database)
docker-compose down -v
```

## Logs

```bash
# All services
docker-compose logs

# Specific service
docker-compose logs mock-server
docker-compose logs pipeline-service
docker-compose logs postgres
```

## Testing Commands

```bash
# Test Flask endpoints
curl http://localhost:5000/api/health
curl "http://localhost:5000/api/customers?page=1&limit=5"
curl http://localhost:5000/api/customers/CUST001

# Ingest data
curl -X POST http://localhost:8000/api/ingest

# Test FastAPI endpoints
curl "http://localhost:8000/api/customers?page=1&limit=5"
curl http://localhost:8000/api/customers/CUST001
```

## Features

### Flask Mock Server
- Loads customer data from JSON file (not hardcoded)
- Pagination support with page and limit parameters
- 404 response for missing customers
- Health check endpoint

### FastAPI Pipeline
- SQLAlchemy ORM model
- Auto-pagination when fetching from Flask
- Upsert logic (insert or update existing records)
- Comprehensive error handling
- Data type conversion for dates and timestamps

## Submission Checklist

- [x] All 3 services start with `docker-compose up`
- [x] Flask serves data with pagination
- [x] FastAPI ingests data successfully
- [x] All API endpoints work
- [x] PostgreSQL stores customer data
- [x] Documentation included

## Evaluation Points (140 Total)

| Component | Points |
|-----------|--------|
| Flask Mock Server | 50 |
| FastAPI Ingestion + Endpoints | 50 |
| Docker Compose | 20 |
| Documentation | 10 |
| Code Quality | 10 |
| **Total** | **140** |

## License

This project is created for assessment purposes.
