# data/seed.py
"""
Seed script — fills the database with realistic dummy data.
Run this ONCE to populate your database.
After running, your database will have:
  - 8 product categories
  - 50 customers (from various Indian cities)
  - 100 products
  - 200 orders
  - 400+ order items
  - 200 payments
"""

import sys
import os
# This line ensures Python can find the 'app' folder
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import date, timedelta
import random
from app.db.connection import SessionLocal, engine
from app.db.models import Base, Category, Customer, Product, Order, OrderItem, Payment
from app.logger import get_logger

logger = get_logger("seed")

# ── Seed data ────────────────────────────────────────────────────────────────

CATEGORIES = [
    "Electronics", "Clothing", "Books", "Home & Kitchen",
    "Sports", "Beauty", "Toys", "Groceries"
]

CUSTOMERS = [
    ("Aarav Sharma",    "aarav.sharma@gmail.com",    "9876543210", "Mumbai",    "Maharashtra"),
    ("Priya Patel",     "priya.patel@yahoo.com",     "9123456780", "Ahmedabad", "Gujarat"),
    ("Rohan Mehta",     "rohan.mehta@gmail.com",     "9012345678", "Pune",      "Maharashtra"),
    ("Sneha Reddy",     "sneha.reddy@outlook.com",   "8901234567", "Hyderabad", "Telangana"),
    ("Vikram Singh",    "vikram.singh@gmail.com",    "8890123456", "Delhi",     "Delhi"),
    ("Ananya Iyer",     "ananya.iyer@gmail.com",     "8789012345", "Chennai",   "Tamil Nadu"),
    ("Karthik Nair",    "karthik.nair@yahoo.com",    "8678901234", "Kochi",     "Kerala"),
    ("Pooja Gupta",     "pooja.gupta@gmail.com",     "8567890123", "Jaipur",    "Rajasthan"),
    ("Arjun Verma",     "arjun.verma@gmail.com",     "8456789012", "Lucknow",   "Uttar Pradesh"),
    ("Divya Krishnan",  "divya.krishnan@gmail.com",  "8345678901", "Bangalore", "Karnataka"),
    ("Rahul Joshi",     "rahul.joshi@gmail.com",     "8234567890", "Kolkata",   "West Bengal"),
    ("Meera Pillai",    "meera.pillai@yahoo.com",    "8123456789", "Trivandrum","Kerala"),
    ("Aditya Kumar",    "aditya.kumar@gmail.com",    "7012345678", "Patna",     "Bihar"),
    ("Lakshmi Devi",    "lakshmi.devi@gmail.com",    "7901234567", "Vijayawada","Andhra Pradesh"),
    ("Sanjay Bhat",     "sanjay.bhat@outlook.com",   "7890123456", "Mangalore", "Karnataka"),
    ("Neha Saxena",     "neha.saxena@gmail.com",     "7789012345", "Agra",      "Uttar Pradesh"),
    ("Tarun Malhotra",  "tarun.malhotra@gmail.com",  "7678901234", "Chandigarh","Punjab"),
    ("Riya Choudhary",  "riya.choudhary@yahoo.com",  "7567890123", "Bhopal",    "Madhya Pradesh"),
    ("Suresh Babu",     "suresh.babu@gmail.com",     "7456789012", "Coimbatore","Tamil Nadu"),
    ("Kavitha Menon",   "kavitha.menon@gmail.com",   "7345678901", "Thrissur",  "Kerala"),
    ("Harish Tiwari",   "harish.tiwari@gmail.com",   "7234567890", "Varanasi",  "Uttar Pradesh"),
    ("Sunita Yadav",    "sunita.yadav@outlook.com",  "7123456789", "Kanpur",    "Uttar Pradesh"),
    ("Deepak Pandey",   "deepak.pandey@gmail.com",   "6012345678", "Allahabad", "Uttar Pradesh"),
    ("Shweta Agarwal",  "shweta.agarwal@gmail.com",  "6901234567", "Meerut",    "Uttar Pradesh"),
    ("Manoj Desai",     "manoj.desai@yahoo.com",     "6890123456", "Surat",     "Gujarat"),
    ("Preethi Rajan",   "preethi.rajan@gmail.com",   "6789012345", "Madurai",   "Tamil Nadu"),
    ("Ajay Kapoor",     "ajay.kapoor@gmail.com",     "6678901234", "Amritsar",  "Punjab"),
    ("Suma Hegde",      "suma.hegde@gmail.com",       "6567890123", "Hubli",     "Karnataka"),
    ("Vinod Chandra",   "vinod.chandra@outlook.com", "6456789012", "Nagpur",    "Maharashtra"),
    ("Rekha Nambiar",   "rekha.nambiar@gmail.com",   "6345678901", "Kozhikode", "Kerala"),
    ("Abhishek Roy",    "abhishek.roy@gmail.com",    "6234567890", "Guwahati",  "Assam"),
    ("Poonam Mishra",   "poonam.mishra@yahoo.com",   "6123456789", "Indore",    "Madhya Pradesh"),
    ("Ganesh Murthy",   "ganesh.murthy@gmail.com",   "5012345678", "Mysore",    "Karnataka"),
    ("Swathi Pillai",   "swathi.pillai@gmail.com",   "5901234567", "Palakkad",  "Kerala"),
    ("Rajesh Khanna",   "rajesh.khanna@gmail.com",   "5890123456", "Jodhpur",   "Rajasthan"),
    ("Nandini Rao",     "nandini.rao@outlook.com",   "5789012345", "Vizag",     "Andhra Pradesh"),
    ("Santosh Gowda",   "santosh.gowda@gmail.com",   "5678901234", "Belgaum",   "Karnataka"),
    ("Usha Kumari",     "usha.kumari@yahoo.com",     "5567890123", "Dhanbad",   "Jharkhand"),
    ("Pavan Reddy",     "pavan.reddy@gmail.com",     "5456789012", "Nizamabad", "Telangana"),
    ("Leela Krishnan",  "leela.krishnan@gmail.com",  "5345678901", "Salem",     "Tamil Nadu"),
    ("Girish Naik",     "girish.naik@gmail.com",     "5234567890", "Panaji",    "Goa"),
    ("Mamta Sharma",    "mamta.sharma@outlook.com",  "5123456789", "Bareilly",  "Uttar Pradesh"),
    ("Prasad Kulkarni", "prasad.kulkarni@gmail.com", "4012345678", "Nashik",    "Maharashtra"),
    ("Vimala Shetty",   "vimala.shetty@yahoo.com",   "4901234567", "Udupi",     "Karnataka"),
    ("Arun Pillai",     "arun.pillai@gmail.com",     "4890123456", "Kollam",    "Kerala"),
    ("Bhavna Jain",     "bhavna.jain@gmail.com",     "4789012345", "Udaipur",   "Rajasthan"),
    ("Nikhil Thakur",   "nikhil.thakur@gmail.com",   "4678901234", "Shimla",    "Himachal Pradesh"),
    ("Chitra Subramanian","chitra.sub@gmail.com",    "4567890123", "Pondicherry","Tamil Nadu"),
    ("Ravi Shankar",    "ravi.shankar@outlook.com",  "4456789012", "Dehradun",  "Uttarakhand"),
    ("Sarala Devi",     "sarala.devi@gmail.com",     "4345678901", "Bhubaneswar","Odisha"),
]

PRODUCTS = [
    # Electronics
    ("Samsung Galaxy S23",        1, 74999, 50,  "Latest Samsung flagship smartphone"),
    ("Apple iPhone 14",           1, 79999, 30,  "Apple iPhone with A15 Bionic chip"),
    ("Sony WH-1000XM5 Headphones",1, 29999, 100, "Noise cancelling wireless headphones"),
    ("Dell Inspiron 15 Laptop",   1, 54999, 25,  "Intel i5, 16GB RAM, 512GB SSD"),
    ("LG 43 inch Smart TV",       1, 34999, 40,  "4K UHD Android Smart TV"),
    ("Canon EOS 1500D Camera",    1, 32999, 20,  "DSLR camera for beginners"),
    ("JBL Bluetooth Speaker",     1, 4999,  200, "Portable waterproof speaker"),
    ("Realme Buds Air 3",         1, 3499,  300, "True wireless earbuds"),
    ("Mi 10000mAh Power Bank",    1, 1299,  500, "Fast charging power bank"),
    ("Logitech Wireless Mouse",   1, 999,   400, "Ergonomic wireless mouse"),
    # Clothing
    ("Levi's 511 Slim Jeans",     2, 3499,  150, "Classic slim fit denim jeans"),
    ("Allen Solly Formal Shirt",  2, 1299,  200, "Cotton formal shirt for men"),
    ("Biba Anarkali Kurta",       2, 1799,  180, "Festive ethnic wear for women"),
    ("Nike Running Shoes",        2, 6999,  120, "Lightweight running shoes"),
    ("Puma Track Pants",          2, 1499,  250, "Comfortable sports track pants"),
    ("Fabindia Cotton Saree",     2, 2499,  80,  "Handloom cotton saree"),
    ("Van Heusen Blazer",         2, 4999,  60,  "Slim fit formal blazer"),
    ("H&M Summer Dress",          2, 1999,  200, "Casual summer dress for women"),
    # Books
    ("Atomic Habits",             3, 499,   500, "Build good habits by James Clear"),
    ("Rich Dad Poor Dad",         3, 350,   600, "Personal finance by Robert Kiyosaki"),
    ("The Alchemist",             3, 299,   700, "Paulo Coelho's masterpiece"),
    ("Wings of Fire",             3, 250,   800, "Autobiography of APJ Abdul Kalam"),
    ("Python Crash Course",       3, 699,   400, "Learn Python programming"),
    ("Clean Code",                3, 799,   300, "Writing clean code by Robert Martin"),
    # Home & Kitchen
    ("Prestige Pressure Cooker",  4, 1899,  300, "5 litre aluminium pressure cooker"),
    ("Philips Air Fryer",         4, 7499,  100, "2.4L digital air fryer"),
    ("Bajaj Mixer Grinder",       4, 2499,  200, "750W mixer grinder 3 jars"),
    ("Cello Water Bottle",        4, 399,   1000,"BPA free insulated bottle"),
    ("Amazon Basics Bedsheet",    4, 999,   500, "King size cotton bedsheet set"),
    ("Tupperware Lunch Box",      4, 799,   400, "4 piece microwave safe set"),
    # Sports
    ("Yonex Badminton Racket",    5, 2299,  150, "Lightweight carbon racket"),
    ("Nivia Football",            5, 899,   200, "Size 5 match quality football"),
    ("Cosco Cricket Bat",         5, 1599,  100, "Kashmir willow cricket bat"),
    ("Boldfit Yoga Mat",          5, 799,   300, "6mm non-slip exercise mat"),
    ("Decathlon Cycling Gloves",  5, 599,   250, "Padded cycling gloves"),
    # Beauty
    ("Lakme Face Wash",           6, 199,   1000,"Oil control face wash 100ml"),
    ("L'Oreal Hair Serum",        6, 349,   800, "Smooth and shine serum 250ml"),
    ("Himalaya Neem Cream",       6, 149,   1200,"Purifying neem face cream"),
    ("Biotique Sunscreen SPF50",  6, 299,   900, "Bio carrot sunscreen lotion"),
    ("Mamaearth Onion Shampoo",   6, 349,   1000,"Anti hair fall shampoo 250ml"),
    # Toys
    ("LEGO Classic Bricks",       7, 1999,  200, "Creative building bricks 500pcs"),
    ("Hot Wheels 20-Car Pack",    7, 1299,  300, "Die-cast miniature cars"),
    ("Funskool Monopoly",         7, 999,   150, "Classic board game"),
    ("Barbie Doll Dreamhouse",    7, 4999,  80,  "Barbie deluxe dreamhouse set"),
    ("Nerf Rival Blaster",        7, 2499,  100, "High-impact foam ball blaster"),
    # Groceries
    ("Tata Salt 1kg",             8, 25,    2000,"Vacuum evaporated iodised salt"),
    ("Aashirvaad Atta 5kg",       8, 279,   1500,"Whole wheat flour"),
    ("Amul Butter 500g",          8, 285,   1000,"Pasteurised table butter"),
    ("Nestle KitKat 12-pack",     8, 240,   800, "Chocolate wafer bars"),
    ("Bru Coffee 200g",           8, 299,   900, "Instant coffee powder"),
]

STATUSES     = ["delivered", "delivered", "delivered", "shipped", "pending", "cancelled"]
PAY_METHODS  = ["credit_card", "debit_card", "upi", "net_banking", "cod"]
PAY_STATUSES = ["paid", "paid", "paid", "pending", "failed"]


def seed():
    # Drop and recreate all tables for a clean seed
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # ── 1. Categories ──────────────────────────────────────────────
        logger.info("Seeding categories...")
        cat_objects = []
        for name in CATEGORIES:
            c = Category(name=name)
            db.add(c)
            cat_objects.append(c)
        db.commit()
        logger.info(f"  {len(cat_objects)} categories added.")

        # ── 2. Customers ───────────────────────────────────────────────
        logger.info("Seeding customers...")
        cust_objects = []
        for i, (name, email, phone, city, state) in enumerate(CUSTOMERS):
            days_ago = random.randint(30, 730)
            c = Customer(
                name=name, email=email, phone=phone,
                city=city, state=state,
                created_at=date.today() - timedelta(days=days_ago)
            )
            db.add(c)
            cust_objects.append(c)
        db.commit()
        logger.info(f"  {len(cust_objects)} customers added.")

        # ── 3. Products ────────────────────────────────────────────────
        logger.info("Seeding products...")
        prod_objects = []
        for (name, cat_id, price, stock, desc) in PRODUCTS:
            p = Product(
                name=name, category_id=cat_id,
                price=price, stock_qty=stock, description=desc
            )
            db.add(p)
            prod_objects.append(p)
        db.commit()
        logger.info(f"  {len(prod_objects)} products added.")

        # ── 4. Orders + OrderItems + Payments ─────────────────────────
        logger.info("Seeding orders, order items, and payments...")
        order_count = 0
        item_count  = 0

        for _ in range(200):
            customer  = random.choice(cust_objects)
            days_ago  = random.randint(1, 365)
            order_date = date.today() - timedelta(days=days_ago)
            status    = random.choice(STATUSES)

            # Pick 1–4 random products for this order
            chosen_products = random.sample(prod_objects, k=random.randint(1, 4))
            total = 0.0
            items_data = []
            for prod in chosen_products:
                qty = random.randint(1, 3)
                total += prod.price * qty
                items_data.append((prod, qty, prod.price))

            order = Order(
                customer_id=customer.customer_id,
                order_date=order_date,
                status=status,
                total_amount=round(total, 2)
            )
            db.add(order)
            db.flush()  # Gets order_id without full commit

            for prod, qty, unit_price in items_data:
                oi = OrderItem(
                    order_id=order.order_id,
                    product_id=prod.product_id,
                    quantity=qty,
                    unit_price=unit_price
                )
                db.add(oi)
                item_count += 1

            # Payment for this order
            payment = Payment(
                order_id=order.order_id,
                method=random.choice(PAY_METHODS),
                status=random.choice(PAY_STATUSES),
                payment_date=order_date + timedelta(days=random.randint(0, 2))
            )
            db.add(payment)
            order_count += 1

        db.commit()
        logger.info(f"  {order_count} orders added.")
        logger.info(f"  {item_count} order items added.")
        logger.info(f"  {order_count} payments added.")
        logger.info("Database seeding complete!")

    except Exception as e:
        db.rollback()
        logger.error(f"Seeding failed: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()