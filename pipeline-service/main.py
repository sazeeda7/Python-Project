from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from database import get_db, init_db
from models.customer import Customer
from services.ingestion import ingest_data

app = FastAPI(title="Customer Data Pipeline API")


@app.on_event("startup")
def startup_event():
    """Initialize database on startup."""
    init_db()


@app.get("/")
def root():
    """Root endpoint."""
    return {"message": "Customer Data Pipeline API"}


@app.post("/api/ingest")
def ingest(db: Session = Depends(get_db)):
    """
    Ingest data from Flask mock server into PostgreSQL.
    Fetches all data with auto-pagination and upserts into database.
    """
    try:
        result = ingest_data(db)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/customers")
def get_customers(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Get paginated list of customers from database.
    Query params: page, limit
    """
    try:
        query = db.query(Customer)
        total = query.count()
        
        offset = (page - 1) * limit
        customers = query.offset(offset).limit(limit).all()
        
        # Convert SQLAlchemy objects to dicts
        customers_data = []
        for customer in customers:
            customers_data.append({
                "customer_id": customer.customer_id,
                "first_name": customer.first_name,
                "last_name": customer.last_name,
                "email": customer.email,
                "phone": customer.phone,
                "address": customer.address,
                "date_of_birth": customer.date_of_birth.isoformat() if customer.date_of_birth else None,
                "account_balance": float(customer.account_balance) if customer.account_balance else None,
                "created_at": customer.created_at.isoformat() if customer.created_at else None
            })
        
        return {
            "data": customers_data,
            "total": total,
            "page": page,
            "limit": limit
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/customers/{customer_id}")
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    """
    Get single customer by ID from database.
    Returns 404 if customer not found.
    """
    try:
        customer = db.query(Customer).filter(Customer.customer_id == customer_id).first()
        
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        
        return {
            "customer_id": customer.customer_id,
            "first_name": customer.first_name,
            "last_name": customer.last_name,
            "email": customer.email,
            "phone": customer.phone,
            "address": customer.address,
            "date_of_birth": customer.date_of_birth.isoformat() if customer.date_of_birth else None,
            "account_balance": float(customer.account_balance) if customer.account_balance else None,
            "created_at": customer.created_at.isoformat() if customer.created_at else None
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
