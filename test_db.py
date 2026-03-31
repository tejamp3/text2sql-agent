# test_db.py
import sys, os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.db.connection import SessionLocal
from app.db.models import Customer, Product, Order, Category
from app.db.schema_loader import get_schema_description, get_sample_rows

def test_database():
    db = SessionLocal()

    customers = db.query(Customer).count()
    products  = db.query(Product).count()
    orders    = db.query(Order).count()
    cats      = db.query(Category).count()

    print(f"\n--- Database Counts ---")
    print(f"Categories : {cats}")
    print(f"Customers  : {customers}")
    print(f"Products   : {products}")
    print(f"Orders     : {orders}")

    print(f"\n--- Sample Customers ---")
    print(get_sample_rows("customers"))

    print(f"\n--- Schema Description (first 500 chars) ---")
    schema = get_schema_description()
    print(schema[:500])

    db.close()
    print("\nPhase 2 Complete! Database is ready.")

if __name__ == "__main__":
    test_database()