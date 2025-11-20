"""
Unit tests for Category CRUD operations.

Tests the database operations for categories without hitting the API endpoints.
"""

import pytest
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from models import Category, Recipe


@pytest.mark.unit
class TestCategoryCRUD:
    """Test suite for Category CRUD operations."""

    def test_create_category(self, db_session: Session):
        """Test creating a new category."""
        # Create category
        category = Category(
            name="Breakfast",
            description="Morning meals and breakfast dishes"
        )

        db_session.add(category)
        db_session.commit()
        db_session.refresh(category)

        # Verify
        assert category.id is not None
        assert category.name == "Breakfast"
        assert category.description == "Morning meals and breakfast dishes"

    def test_create_category_without_description(self, db_session: Session):
        """Test creating a category without description (optional field)."""
        # Create category
        category = Category(name="Lunch")

        db_session.add(category)
        db_session.commit()
        db_session.refresh(category)

        # Verify
        assert category.id is not None
        assert category.name == "Lunch"
        assert category.description is None

    def test_read_category(self, db_session: Session, sample_categories: list[Category]):
        """Test reading a category by ID."""
        # Read category
        category = db_session.query(Category).filter(Category.id == sample_categories[0].id).first()

        # Verify
        assert category is not None
        assert category.id == sample_categories[0].id
        assert category.name == sample_categories[0].name

    def test_read_all_categories(self, db_session: Session, sample_categories: list[Category]):
        """Test reading all categories."""
        # Read all categories
        categories = db_session.query(Category).all()

        # Verify
        assert len(categories) == 4
        assert all(isinstance(c, Category) for c in categories)

    def test_read_category_by_name(self, db_session: Session, sample_categories: list[Category]):
        """Test finding a category by name."""
        # Read category by name
        category = db_session.query(Category).filter(Category.name == "Desserts").first()

        # Verify
        assert category is not None
        assert category.name == "Desserts"
        assert category.description == "Sweet treats and desserts"

    def test_update_category(self, db_session: Session, sample_categories: list[Category]):
        """Test updating a category."""
        category = sample_categories[0]

        # Update category
        category.name = "Updated Desserts"
        category.description = "Updated description"

        db_session.commit()
        db_session.refresh(category)

        # Verify
        assert category.name == "Updated Desserts"
        assert category.description == "Updated description"

    def test_delete_category(self, db_session: Session, sample_categories: list[Category]):
        """Test deleting a category."""
        category = sample_categories[0]
        category_id = category.id

        # Delete category
        db_session.delete(category)
        db_session.commit()

        # Verify
        deleted_category = db_session.query(Category).filter(Category.id == category_id).first()
        assert deleted_category is None

    def test_category_name_unique(self, db_session: Session, sample_categories: list[Category]):
        """Test that category names must be unique."""
        # Try to create category with duplicate name
        duplicate_category = Category(
            name="Desserts",  # Already exists
            description="Duplicate"
        )

        db_session.add(duplicate_category)

        # Should raise an error on commit
        with pytest.raises(IntegrityError):
            db_session.commit()

        db_session.rollback()

    def test_category_requires_name(self, db_session: Session):
        """Test that category requires a name."""
        # Try to create category without name
        category = Category(description="No name")

        db_session.add(category)

        # Should raise an error on commit
        with pytest.raises(Exception):
            db_session.commit()

        db_session.rollback()

    def test_category_with_recipes(self, db_session: Session, sample_recipe):
        """Test that category maintains relationship with recipes."""
        # Get the category from the sample recipe
        category = sample_recipe.categories[0]

        # Verify relationship
        assert len(category.recipes) > 0
        assert sample_recipe in category.recipes

    def test_delete_category_removes_from_recipes(self, db_session: Session, sample_recipe):
        """Test that deleting a category removes it from recipes but doesn't delete recipes."""
        # Get the recipe and its category
        recipe_id = sample_recipe.id
        category = sample_recipe.categories[0]
        category_id = category.id

        # Verify initial state
        assert len(sample_recipe.categories) == 1

        # Delete category
        db_session.delete(category)
        db_session.commit()

        # Refresh recipe
        db_session.expire(sample_recipe)
        recipe = db_session.query(Recipe).filter(Recipe.id == recipe_id).first()

        # Verify recipe still exists but category is removed
        assert recipe is not None
        assert len(recipe.categories) == 0

        # Verify category is deleted
        deleted_category = db_session.query(Category).filter(Category.id == category_id).first()
        assert deleted_category is None
