"""
Pytest configuration and fixtures for backend tests.

This module provides shared test fixtures including:
- Test database setup and teardown
- Test client for API integration tests
- Sample data fixtures
"""

import os
import pytest
from typing import Generator
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from database import Base, get_db
from main import app
from models import Recipe, Category, Ingredient

# Use in-memory SQLite for testing - much faster than PostgreSQL and fully isolated
# Each test gets a fresh database that's destroyed after the test completes
# :memory: means the database only exists in RAM, not on disk
TEST_DATABASE_URL = "sqlite:///:memory:"

# Create test engine with SQLite-specific optimizations
test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},  # Required for SQLite with threading
    poolclass=StaticPool,  # Use a single connection shared across all tests
    # StaticPool ensures all tests use the same in-memory database instance
    # This is critical because SQLite :memory: databases are per-connection
)

# Create test session factory
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="function")
def db_session() -> Generator[Session, None, None]:
    """
    Create a fresh database session for each test.

    This fixture:
    1. Creates all tables in the test database
    2. Yields a database session
    3. Tears down all tables after the test

    Yields:
        Session: SQLAlchemy database session for testing
    """
    # Create all tables
    Base.metadata.create_all(bind=test_engine)

    # Create a new session for the test
    session = TestSessionLocal()

    try:
        yield session
    finally:
        session.close()
        # Drop all tables after the test
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
def client(db_session: Session) -> Generator[TestClient, None, None]:
    """
    Create a test client with a test database session.

    This fixture overrides the get_db dependency to use the test database.

    Args:
        db_session: Test database session fixture

    Yields:
        TestClient: FastAPI test client
    """
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    # Clean up
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
def sample_categories(db_session: Session) -> list[Category]:
    """
    Create sample categories for testing.

    Args:
        db_session: Test database session

    Returns:
        list[Category]: List of created category objects
    """
    categories = [
        Category(name="Desserts", description="Sweet treats and desserts"),
        Category(name="Main Course", description="Main dishes and entrees"),
        Category(name="Appetizers", description="Starters and appetizers"),
        Category(name="Vegetarian", description="Vegetarian dishes"),
    ]

    for category in categories:
        db_session.add(category)

    db_session.commit()

    for category in categories:
        db_session.refresh(category)

    return categories


@pytest.fixture(scope="function")
def sample_recipe(db_session: Session, sample_categories: list[Category]) -> Recipe:
    """
    Create a sample recipe with ingredients for testing.

    Args:
        db_session: Test database session
        sample_categories: Sample categories fixture

    Returns:
        Recipe: Created recipe object
    """
    recipe = Recipe(
        title="Chocolate Chip Cookies",
        description="Classic homemade chocolate chip cookies",
        instructions="1. Preheat oven to 375°F. 2. Mix ingredients. 3. Bake for 10-12 minutes.",
        prep_time=15,
        cook_time=12,
        servings=24
    )

    # Add categories
    recipe.categories = [sample_categories[0]]  # Desserts

    db_session.add(recipe)
    db_session.commit()
    db_session.refresh(recipe)

    # Add ingredients
    ingredients = [
        Ingredient(recipe_id=recipe.id, name="flour", amount="2", unit="cups"),
        Ingredient(recipe_id=recipe.id, name="butter", amount="1", unit="cup"),
        Ingredient(recipe_id=recipe.id, name="sugar", amount="1", unit="cup"),
        Ingredient(recipe_id=recipe.id, name="chocolate chips", amount="2", unit="cups"),
    ]

    for ingredient in ingredients:
        db_session.add(ingredient)

    db_session.commit()
    db_session.refresh(recipe)

    return recipe


@pytest.fixture(scope="function")
def sample_recipes(db_session: Session, sample_categories: list[Category]) -> list[Recipe]:
    """
    Create multiple sample recipes for testing list operations.

    Args:
        db_session: Test database session
        sample_categories: Sample categories fixture

    Returns:
        list[Recipe]: List of created recipe objects
    """
    recipes = [
        Recipe(
            title="Spaghetti Carbonara",
            description="Traditional Italian pasta dish",
            instructions="Cook pasta, mix with eggs and cheese",
            prep_time=10,
            cook_time=15,
            servings=4
        ),
        Recipe(
            title="Caesar Salad",
            description="Classic Caesar salad with homemade dressing",
            instructions="Prepare dressing, toss with lettuce and croutons",
            prep_time=20,
            cook_time=0,
            servings=2
        ),
        Recipe(
            title="Vegetable Stir Fry",
            description="Quick and healthy vegetable stir fry",
            instructions="Chop vegetables, stir fry in wok",
            prep_time=15,
            cook_time=10,
            servings=3
        ),
    ]

    # Add categories
    recipes[0].categories = [sample_categories[1]]  # Main Course
    recipes[1].categories = [sample_categories[2]]  # Appetizers
    recipes[2].categories = [sample_categories[1], sample_categories[3]]  # Main Course, Vegetarian

    for recipe in recipes:
        db_session.add(recipe)

    db_session.commit()

    for recipe in recipes:
        db_session.refresh(recipe)

    return recipes


@pytest.fixture(scope="function")
def auth_headers() -> dict[str, str]:
    """
    Provide authentication headers for testing (if auth is implemented).

    Returns:
        dict: Headers dictionary with authorization
    """
    return {
        "Content-Type": "application/json",
    }


# Configuration for pytest
def pytest_configure(config):
    """Configure pytest with custom markers."""
    config.addinivalue_line(
        "markers", "unit: mark test as a unit test"
    )
    config.addinivalue_line(
        "markers", "integration: mark test as an integration test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )
