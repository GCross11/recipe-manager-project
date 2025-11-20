"""
Unit tests for Recipe CRUD operations.

Tests the database operations for recipes without hitting the API endpoints.
"""

import pytest
from sqlalchemy.orm import Session

from models import Recipe, Category, Ingredient


@pytest.mark.unit
class TestRecipeCRUD:
    """Test suite for Recipe CRUD operations."""

    def test_create_recipe(self, db_session: Session, sample_categories: list[Category]):
        """Test creating a new recipe."""
        # Create recipe
        recipe = Recipe(
            title="Test Recipe",
            description="A test recipe",
            instructions="Test instructions",
            prep_time=10,
            cook_time=20,
            servings=4
        )
        recipe.categories = [sample_categories[0]]

        db_session.add(recipe)
        db_session.commit()
        db_session.refresh(recipe)

        # Verify
        assert recipe.id is not None
        assert recipe.title == "Test Recipe"
        assert recipe.description == "A test recipe"
        assert recipe.prep_time == 10
        assert recipe.cook_time == 20
        assert recipe.servings == 4
        assert len(recipe.categories) == 1
        assert recipe.categories[0].name == "Desserts"

    def test_create_recipe_with_ingredients(self, db_session: Session):
        """Test creating a recipe with ingredients."""
        # Create recipe
        recipe = Recipe(
            title="Recipe with Ingredients",
            instructions="Mix and cook",
            prep_time=5,
            cook_time=15,
            servings=2
        )

        db_session.add(recipe)
        db_session.commit()
        db_session.refresh(recipe)

        # Add ingredients
        ingredients = [
            Ingredient(recipe_id=recipe.id, name="salt", amount="1", unit="tsp"),
            Ingredient(recipe_id=recipe.id, name="pepper", amount="1", unit="tsp"),
        ]

        for ingredient in ingredients:
            db_session.add(ingredient)

        db_session.commit()
        db_session.refresh(recipe)

        # Verify
        assert len(recipe.ingredients) == 2
        assert recipe.ingredients[0].name == "salt"
        assert recipe.ingredients[1].name == "pepper"

    def test_read_recipe(self, db_session: Session, sample_recipe: Recipe):
        """Test reading a recipe by ID."""
        # Read recipe
        recipe = db_session.query(Recipe).filter(Recipe.id == sample_recipe.id).first()

        # Verify
        assert recipe is not None
        assert recipe.id == sample_recipe.id
        assert recipe.title == sample_recipe.title
        assert len(recipe.ingredients) > 0
        assert len(recipe.categories) > 0

    def test_read_all_recipes(self, db_session: Session, sample_recipes: list[Recipe]):
        """Test reading all recipes."""
        # Read all recipes
        recipes = db_session.query(Recipe).all()

        # Verify
        assert len(recipes) == 3
        assert all(isinstance(r, Recipe) for r in recipes)

    def test_read_recipes_by_category(self, db_session: Session, sample_recipes: list[Recipe], sample_categories: list[Category]):
        """Test filtering recipes by category."""
        # Get "Main Course" category
        main_course = sample_categories[1]

        # Query recipes with Main Course category
        recipes = db_session.query(Recipe).join(Recipe.categories).filter(Category.id == main_course.id).all()

        # Verify (should have 2 recipes: Spaghetti Carbonara and Vegetable Stir Fry)
        assert len(recipes) == 2
        recipe_titles = [r.title for r in recipes]
        assert "Spaghetti Carbonara" in recipe_titles
        assert "Vegetable Stir Fry" in recipe_titles

    def test_update_recipe(self, db_session: Session, sample_recipe: Recipe):
        """Test updating a recipe."""
        # Update recipe
        sample_recipe.title = "Updated Title"
        sample_recipe.prep_time = 30
        sample_recipe.servings = 8

        db_session.commit()
        db_session.refresh(sample_recipe)

        # Verify
        assert sample_recipe.title == "Updated Title"
        assert sample_recipe.prep_time == 30
        assert sample_recipe.servings == 8

    def test_update_recipe_categories(self, db_session: Session, sample_recipe: Recipe, sample_categories: list[Category]):
        """Test updating recipe categories."""
        # Update categories
        original_categories = len(sample_recipe.categories)
        sample_recipe.categories = [sample_categories[1], sample_categories[2]]

        db_session.commit()
        db_session.refresh(sample_recipe)

        # Verify
        assert len(sample_recipe.categories) == 2
        assert sample_recipe.categories[0].name == "Main Course"
        assert sample_recipe.categories[1].name == "Appetizers"

    def test_delete_recipe(self, db_session: Session, sample_recipe: Recipe):
        """Test deleting a recipe."""
        recipe_id = sample_recipe.id

        # Delete recipe
        db_session.delete(sample_recipe)
        db_session.commit()

        # Verify
        deleted_recipe = db_session.query(Recipe).filter(Recipe.id == recipe_id).first()
        assert deleted_recipe is None

    def test_delete_recipe_cascades_ingredients(self, db_session: Session, sample_recipe: Recipe):
        """Test that deleting a recipe also deletes its ingredients."""
        recipe_id = sample_recipe.id
        ingredient_count = len(sample_recipe.ingredients)

        # Verify ingredients exist
        assert ingredient_count > 0

        # Delete recipe
        db_session.delete(sample_recipe)
        db_session.commit()

        # Verify ingredients are deleted
        remaining_ingredients = db_session.query(Ingredient).filter(Ingredient.recipe_id == recipe_id).all()
        assert len(remaining_ingredients) == 0

    def test_recipe_requires_title(self, db_session: Session):
        """Test that recipe requires a title."""
        # Try to create recipe without title
        recipe = Recipe(
            instructions="Test instructions",
            prep_time=10
        )

        db_session.add(recipe)

        # Should raise an error on commit
        with pytest.raises(Exception):  # SQLAlchemy will raise an IntegrityError
            db_session.commit()

        db_session.rollback()

    def test_recipe_requires_instructions(self, db_session: Session):
        """Test that recipe requires instructions."""
        # Try to create recipe without instructions
        recipe = Recipe(
            title="Test Recipe",
            prep_time=10
        )

        db_session.add(recipe)

        # Should raise an error on commit
        with pytest.raises(Exception):  # SQLAlchemy will raise an IntegrityError
            db_session.commit()

        db_session.rollback()

    def test_recipe_timestamps(self, db_session: Session):
        """Test that recipe timestamps are set automatically."""
        # Create recipe
        recipe = Recipe(
            title="Timestamp Test",
            instructions="Test instructions"
        )

        db_session.add(recipe)
        db_session.commit()
        db_session.refresh(recipe)

        # Verify timestamps
        assert recipe.created_at is not None
        assert recipe.updated_at is not None
        assert recipe.created_at == recipe.updated_at  # Should be same initially
