"""
Integration tests for Recipe API endpoints.

Tests the FastAPI endpoints for recipe management.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from models import Recipe, Category


@pytest.mark.integration
class TestRecipeAPI:
    """Test suite for Recipe API endpoints."""

    def test_list_recipes_empty(self, client: TestClient):
        """Test listing recipes when database is empty."""
        response = client.get("/api/recipes")

        assert response.status_code == 200
        assert response.json() == []

    def test_list_recipes(self, client: TestClient, sample_recipes: list[Recipe]):
        """Test listing all recipes."""
        response = client.get("/api/recipes")

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3
        assert all("id" in recipe for recipe in data)
        assert all("title" in recipe for recipe in data)
        assert all("categories" in recipe for recipe in data)

    def test_list_recipes_filter_by_category(self, client: TestClient, sample_recipes: list[Recipe], sample_categories: list[Category]):
        """Test filtering recipes by category."""
        main_course_id = sample_categories[1].id

        response = client.get(f"/api/recipes?category_id={main_course_id}")

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2  # Spaghetti Carbonara and Vegetable Stir Fry
        recipe_titles = [r["title"] for r in data]
        assert "Spaghetti Carbonara" in recipe_titles
        assert "Vegetable Stir Fry" in recipe_titles

    def test_get_recipe(self, client: TestClient, sample_recipe: Recipe):
        """Test getting a specific recipe by ID."""
        response = client.get(f"/api/recipes/{sample_recipe.id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == sample_recipe.id
        assert data["title"] == sample_recipe.title
        assert data["description"] == sample_recipe.description
        assert "ingredients" in data
        assert "categories" in data
        assert len(data["ingredients"]) > 0

    def test_get_recipe_not_found(self, client: TestClient):
        """Test getting a non-existent recipe."""
        response = client.get("/api/recipes/99999")

        assert response.status_code == 404
        assert "detail" in response.json()

    def test_create_recipe_minimal(self, client: TestClient):
        """Test creating a recipe with minimal required fields."""
        recipe_data = {
            "title": "New Recipe",
            "instructions": "Cook it well",
            "category_ids": [],
            "ingredients": []
        }

        response = client.post("/api/recipes", json=recipe_data)

        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "New Recipe"
        assert data["instructions"] == "Cook it well"
        assert data["id"] is not None

    def test_create_recipe_full(self, client: TestClient, sample_categories: list[Category]):
        """Test creating a recipe with all fields."""
        recipe_data = {
            "title": "Complete Recipe",
            "description": "A fully detailed recipe",
            "instructions": "Step by step instructions",
            "prep_time": 20,
            "cook_time": 30,
            "servings": 4,
            "category_ids": [sample_categories[0].id],
            "ingredients": [
                {"name": "ingredient1", "amount": "2", "unit": "cups"},
                {"name": "ingredient2", "amount": "1", "unit": "tsp"}
            ]
        }

        response = client.post("/api/recipes", json=recipe_data)

        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Complete Recipe"
        assert data["prep_time"] == 20
        assert data["cook_time"] == 30
        assert data["servings"] == 4
        assert len(data["ingredients"]) == 2
        assert len(data["categories"]) == 1
        assert data["categories"][0]["name"] == "Desserts"

    def test_create_recipe_invalid_category(self, client: TestClient):
        """Test creating a recipe with invalid category ID."""
        recipe_data = {
            "title": "Invalid Category Recipe",
            "instructions": "Test",
            "category_ids": [99999],
            "ingredients": []
        }

        response = client.post("/api/recipes", json=recipe_data)

        assert response.status_code == 400
        assert "detail" in response.json()

    def test_create_recipe_missing_title(self, client: TestClient):
        """Test creating a recipe without required title."""
        recipe_data = {
            "instructions": "Test instructions",
            "category_ids": [],
            "ingredients": []
        }

        response = client.post("/api/recipes", json=recipe_data)

        assert response.status_code == 422  # Validation error

    def test_create_recipe_missing_instructions(self, client: TestClient):
        """Test creating a recipe without required instructions."""
        recipe_data = {
            "title": "No Instructions Recipe",
            "category_ids": [],
            "ingredients": []
        }

        response = client.post("/api/recipes", json=recipe_data)

        assert response.status_code == 422  # Validation error

    def test_update_recipe(self, client: TestClient, sample_recipe: Recipe):
        """Test updating a recipe."""
        update_data = {
            "title": "Updated Recipe Title",
            "prep_time": 25
        }

        response = client.put(f"/api/recipes/{sample_recipe.id}", json=update_data)

        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated Recipe Title"
        assert data["prep_time"] == 25

    def test_update_recipe_categories(self, client: TestClient, sample_recipe: Recipe, sample_categories: list[Category]):
        """Test updating recipe categories."""
        update_data = {
            "category_ids": [sample_categories[1].id, sample_categories[2].id]
        }

        response = client.put(f"/api/recipes/{sample_recipe.id}", json=update_data)

        assert response.status_code == 200
        data = response.json()
        assert len(data["categories"]) == 2

    def test_update_recipe_ingredients(self, client: TestClient, sample_recipe: Recipe):
        """Test updating recipe ingredients."""
        update_data = {
            "ingredients": [
                {"name": "new ingredient", "amount": "3", "unit": "cups"}
            ]
        }

        response = client.put(f"/api/recipes/{sample_recipe.id}", json=update_data)

        assert response.status_code == 200
        data = response.json()
        assert len(data["ingredients"]) == 1
        assert data["ingredients"][0]["name"] == "new ingredient"

    def test_update_recipe_not_found(self, client: TestClient):
        """Test updating a non-existent recipe."""
        update_data = {"title": "Updated"}

        response = client.put("/api/recipes/99999", json=update_data)

        assert response.status_code == 404

    def test_delete_recipe(self, client: TestClient, sample_recipe: Recipe):
        """Test deleting a recipe."""
        recipe_id = sample_recipe.id

        response = client.delete(f"/api/recipes/{recipe_id}")

        assert response.status_code == 204

        # Verify recipe is deleted
        get_response = client.get(f"/api/recipes/{recipe_id}")
        assert get_response.status_code == 404

    def test_delete_recipe_not_found(self, client: TestClient):
        """Test deleting a non-existent recipe."""
        response = client.delete("/api/recipes/99999")

        assert response.status_code == 404

    def test_recipe_validation_negative_prep_time(self, client: TestClient):
        """Test that negative prep time is rejected."""
        recipe_data = {
            "title": "Invalid Prep Time",
            "instructions": "Test",
            "prep_time": -10,
            "category_ids": [],
            "ingredients": []
        }

        response = client.post("/api/recipes", json=recipe_data)

        assert response.status_code == 422

    def test_recipe_validation_negative_servings(self, client: TestClient):
        """Test that invalid servings are rejected."""
        recipe_data = {
            "title": "Invalid Servings",
            "instructions": "Test",
            "servings": 0,  # Must be at least 1
            "category_ids": [],
            "ingredients": []
        }

        response = client.post("/api/recipes", json=recipe_data)

        assert response.status_code == 422

    def test_health_endpoint(self, client: TestClient):
        """Test the health check endpoint."""
        response = client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

    def test_root_endpoint(self, client: TestClient):
        """Test the root endpoint."""
        response = client.get("/")

        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "endpoints" in data
