import requests
import dlt
from sqlalchemy.orm import Session
from models.customer import Customer


MOCK_SERVER_URL = "http://mock-server:5000"


def fetch_all_customers():
    """Fetch all customers from Flask mock server with auto-pagination."""
    all_customers = []
    page = 1
    limit = 100
    
    while True:
        response = requests.get(
            f"{MOCK_SERVER_URL}/api/customers",
            params={"page": page, "limit": limit}
        )
        response.raise_for_status()
        data = response.json()
        
        customers = data.get("data", [])
        if not customers:
            break
            
        all_customers.extend(customers)
        
        # Check if we've fetched all records
        total = data.get("total", 0)
        if len(all_customers) >= total:
            break
            
        page += 1
    
    return all_customers


def upsert_customers(db: Session, customers: list):
    """Upsert customers into PostgreSQL."""
    records_processed = 0
    
    for customer_data in customers:
        customer_id = customer_data.get("customer_id")
        
        # Check if customer exists
        existing_customer = db.query(Customer).filter(
            Customer.customer_id == customer_id
        ).first()
        
        if existing_customer:
            # Update existing customer
            existing_customer.first_name = customer_data.get("first_name")
            existing_customer.last_name = customer_data.get("last_name")
            existing_customer.email = customer_data.get("email")
            existing_customer.phone = customer_data.get("phone")
            existing_customer.address = customer_data.get("address")
            
            dob = customer_data.get("date_of_birth")
            if dob:
                from datetime import datetime
                existing_customer.date_of_birth = datetime.strptime(dob, "%Y-%m-%d").date() if isinstance(dob, str) else dob
            
            balance = customer_data.get("account_balance")
            if balance is not None:
                existing_customer.account_balance = balance
            
            created = customer_data.get("created_at")
            if created:
                from datetime import datetime
                if isinstance(created, str):
                    existing_customer.created_at = datetime.fromisoformat(created.replace("Z", "+00:00"))
                else:
                    existing_customer.created_at = created
        else:
            # Create new customer
            new_customer = Customer(
                customer_id=customer_id,
                first_name=customer_data.get("first_name"),
                last_name=customer_data.get("last_name"),
                email=customer_data.get("email"),
                phone=customer_data.get("phone"),
                address=customer_data.get("address"),
                date_of_birth=customer_data.get("date_of_birth"),
                account_balance=customer_data.get("account_balance"),
                created_at=customer_data.get("created_at")
            )
            
            # Convert string dates to proper types
            from datetime import datetime
            
            dob = customer_data.get("date_of_birth")
            if dob and isinstance(dob, str):
                new_customer.date_of_birth = datetime.strptime(dob, "%Y-%m-%d").date()
            
            created = customer_data.get("created_at")
            if created and isinstance(created, str):
                new_customer.created_at = datetime.fromisoformat(created.replace("Z", "+00:00"))
            
            db.add(new_customer)
        
        records_processed += 1
    
    db.commit()
    return records_processed


def ingest_data(db: Session):
    """Main ingestion function."""
    try:
        customers = fetch_all_customers()
        records_processed = upsert_customers(db, customers)
        return {"status": "success", "records_processed": records_processed}
    except Exception as e:
        db.rollback()
        raise e
