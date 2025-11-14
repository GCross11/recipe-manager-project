"""
Test script to verify database connection and models are working correctly.
"""

from database import SessionLocal, engine
from models import Recipe, Category, Ingredient
from sqlalchemy import text


def test_connection():
    """Test basic database connection."""
    print("Testing database connection...")
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version();"))
            version = result.fetchone()[0]
            print(f"✓ Connected to PostgreSQL: {version}\n")
            return True
    except Exception as e:
        print(f"✗ Connection failed: {e}\n")
        return False


def test_create_recipe():
    """Test creating a recipe with ingredients and categories."""
    print("Testing recipe creation...")
    db = SessionLocal()
    try:
        # Create a category
        category = Category(
            name="Desserts",
            description="Sweet treats and desserts"
        )
        db.add(category)
        db.commit()
        db.refresh(category)
        print(f"✓ Created category: {category.name} (ID: {category.id})")

        # Create a recipe
        recipe = Recipe(
            title="Chocolate Chip Cookies",
            description="Classic homemade chocolate chip cookies",
            instructions="1. Preheat oven to 375°F. 2. Mix ingredients. 3. Bake for 10-12 minutes.",
            prep_time=15,
            cook_time=12,
            servings=24
        )

        # Add ingredients
        recipe.ingredients = [
            Ingredient(name="flour", amount="2", unit="cups"),
            Ingredient(name="butter", amount="1", unit="cup"),
            Ingredient(name="sugar", amount="3/4", unit="cup"),
            Ingredient(name="chocolate chips", amount="2", unit="cups"),
            Ingredient(name="eggs", amount="2", unit="whole"),
        ]

        # Add category
        recipe.categories.append(category)

        db.add(recipe)
        db.commit()
        db.refresh(recipe)

        print(f"✓ Created recipe: {recipe.title} (ID: {recipe.id})")
        print(f"  - Ingredients: {len(recipe.ingredients)}")
        print(f"  - Categories: {[c.name for c in recipe.categories]}")
        print(f"  - Prep time: {recipe.prep_time} minutes")
        print(f"  - Cook time: {recipe.cook_time} minutes\n")

        return recipe.id
    except Exception as e:
        print(f"✗ Recipe creation failed: {e}\n")
        db.rollback()
        return None
    finally:
        db.close()


def test_query_recipe(recipe_id):
    """Test querying a recipe from the database."""
    print("Testing recipe query...")
    db = SessionLocal()
    try:
        recipe = db.query(Recipe).filter(Recipe.id == recipe_id).first()

        if recipe:
            print(f"✓ Found recipe: {recipe.title}")
            print(f"  - Description: {recipe.description}")
            print(f"  - Servings: {recipe.servings}")
            print(f"  - Total time: {recipe.prep_time + recipe.cook_time} minutes")
            print(f"  - Ingredients:")
            for ing in recipe.ingredients:
                print(f"    • {ing.amount} {ing.unit} {ing.name}")
            print(f"  - Categories: {', '.join([c.name for c in recipe.categories])}")
            print(f"  - Created at: {recipe.created_at}\n")
            return True
        else:
            print(f"✗ Recipe with ID {recipe_id} not found\n")
            return False
    except Exception as e:
        print(f"✗ Query failed: {e}\n")
        return False
    finally:
        db.close()


def test_list_all():
    """Test listing all recipes."""
    print("Testing list all recipes...")
    db = SessionLocal()
    try:
        recipes = db.query(Recipe).all()
        categories = db.query(Category).all()

        print(f"✓ Total recipes in database: {len(recipes)}")
        print(f"✓ Total categories in database: {len(categories)}")

        for recipe in recipes:
            print(f"  - {recipe.title} ({len(recipe.ingredients)} ingredients)")
        print()
        return True
    except Exception as e:
        print(f"✗ List query failed: {e}\n")
        return False
    finally:
        db.close()


def cleanup():
    """Clean up test data."""
    print("Cleaning up test data...")
    db = SessionLocal()
    try:
        # Delete all recipes (will cascade to ingredients and recipe_category)
        db.query(Recipe).delete()
        db.query(Category).delete()
        db.commit()
        print("✓ Test data cleaned up\n")
    except Exception as e:
        print(f"✗ Cleanup failed: {e}\n")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    print("=" * 60)
    print("DATABASE CONNECTION AND MODELS TEST")
    print("=" * 60)
    print()

    # Run tests
    if test_connection():
        recipe_id = test_create_recipe()
        if recipe_id:
            test_query_recipe(recipe_id)
            test_list_all()

            # Clean up test data by default
            # To keep test data, comment out the cleanup() call below
            cleanup()

    print("=" * 60)
    print("TEST COMPLETE")
    print("=" * 60)
