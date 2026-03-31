# app/db/models.py
"""
Models = Python classes that represent database tables.
Each class = one table.
Each class attribute = one column.

This is called ORM (Object Relational Mapping).
You write Python, SQLAlchemy creates the SQL tables.
"""

from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.db.connection import Base


class Category(Base):
    __tablename__ = "categories"

    category_id = Column(Integer, primary_key=True, index=True)
    name        = Column(String(100), nullable=False, unique=True)

    # This means: one Category has many Products
    products = relationship("Product", back_populates="category")


class Customer(Base):
    __tablename__ = "customers"

    customer_id = Column(Integer, primary_key=True, index=True)
    name        = Column(String(150), nullable=False)
    email       = Column(String(150), unique=True, nullable=False)
    phone       = Column(String(20))
    city        = Column(String(100))
    state       = Column(String(100))
    created_at  = Column(Date, nullable=False)

    orders = relationship("Order", back_populates="customer")


class Product(Base):
    __tablename__ = "products"

    product_id  = Column(Integer, primary_key=True, index=True)
    name        = Column(String(200), nullable=False)
    category_id = Column(Integer, ForeignKey("categories.category_id"))
    price       = Column(Float, nullable=False)
    stock_qty   = Column(Integer, default=0)
    description = Column(Text)

    category    = relationship("Category", back_populates="products")
    order_items = relationship("OrderItem", back_populates="product")


class Order(Base):
    __tablename__ = "orders"

    order_id     = Column(Integer, primary_key=True, index=True)
    customer_id  = Column(Integer, ForeignKey("customers.customer_id"))
    order_date   = Column(Date, nullable=False)
    status       = Column(String(50), default="pending")
    total_amount = Column(Float, nullable=False)

    customer    = relationship("Customer", back_populates="orders")
    order_items = relationship("OrderItem", back_populates="order")
    payments    = relationship("Payment", back_populates="order")


class OrderItem(Base):
    __tablename__ = "order_items"

    item_id    = Column(Integer, primary_key=True, index=True)
    order_id   = Column(Integer, ForeignKey("orders.order_id"))
    product_id = Column(Integer, ForeignKey("products.product_id"))
    quantity   = Column(Integer, nullable=False)
    unit_price = Column(Float, nullable=False)

    order   = relationship("Order", back_populates="order_items")
    product = relationship("Product", back_populates="order_items")


class Payment(Base):
    __tablename__ = "payments"

    payment_id   = Column(Integer, primary_key=True, index=True)
    order_id     = Column(Integer, ForeignKey("orders.order_id"))
    method       = Column(String(50))   # e.g. credit_card, upi, cod
    status       = Column(String(50))   # paid, pending, failed
    payment_date = Column(Date)

    order = relationship("Order", back_populates="payments")