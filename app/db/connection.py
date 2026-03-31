# app/db/connection.py
"""
This module manages the database connection.
We use SQLAlchemy — the most popular Python database library.

Think of SQLAlchemy as a translator between Python and SQL.
Instead of writing raw SQL to set up tables, we describe
them in Python and SQLAlchemy handles the rest.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.config import settings
from app.logger import get_logger

logger = get_logger(__name__)

# The 'engine' is the actual connection to the database file.
# check_same_thread=False is needed for SQLite to work with FastAPI.
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False  # Set True if you want to see every SQL query in terminal
)

# A 'session' is like a conversation with the database.
# You open one, do your work, then close it.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base is the parent class all our table models will inherit from.
Base = declarative_base()


def get_db():
    """
    This is a 'dependency' — FastAPI will call this automatically
    to give each API request its own database session,
    then close it cleanly when the request is done.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Creates all tables in the database if they don't exist yet."""
    logger.info("Initializing database...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully.")