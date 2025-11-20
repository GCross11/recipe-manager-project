"""
Database configuration and session management using SQLAlchemy.

This module sets up the database connection, session management, and base class
for all database models.
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Database connection parameters from environment variables
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "recipe_db")
DB_USER = os.getenv("DB_USER", "recipe_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "recipe_password")

# Construct database URL
# Using postgresql+psycopg:// for psycopg3 (not psycopg2)
DATABASE_URL = f"postgresql+psycopg://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Create SQLAlchemy engine with optimized connection pooling
# echo=True logs all SQL statements - useful for debugging, disable in production
engine = create_engine(
    DATABASE_URL,
    echo=True,
    pool_pre_ping=True,  # Test connection health before use - prevents stale connections
    pool_size=5,  # Base pool size - maintains 5 persistent connections
    max_overflow=10  # Allow up to 10 additional connections during traffic spikes (15 total)
    # Note: Total connections = pool_size + max_overflow
    # Tune these based on your database's max_connections setting
)

# Create SessionLocal class for database sessions
# autocommit=False: Don't automatically commit transactions
# autoflush=False: Don't automatically flush changes
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for all database models
Base = declarative_base()


def get_db():
    """
    Dependency function to get database session.

    This function is used as a FastAPI dependency to provide
    database sessions to route handlers. It ensures proper
    session lifecycle management with automatic cleanup.

    Yields:
        Session: SQLAlchemy database session

    Example:
        @app.get("/items")
        def get_items(db: Session = Depends(get_db)):
            return db.query(Item).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Initialize the database by creating all tables.

    This function creates all tables defined in the models.
    It should be called once during application startup.

    Note: In production, use Alembic migrations instead of this function.
    """
    from backend import models  # Import models to register them
    Base.metadata.create_all(bind=engine)
