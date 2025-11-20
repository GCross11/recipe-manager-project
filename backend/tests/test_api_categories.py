"""
Integration tests for Category API endpoints.

Tests the FastAPI endpoints for category management.
Note: Only tests endpoints that currently exist (list, create).
TODO: Add tests for get, update, delete when those endpoints are implemented.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from models import Category


@pytest.mark.integration
class TestCategoryAPI:
    """Test suite for Category API endpoints."""

    def test_list_categories_empty(self, client: TestClient):
        """Test listing categories when database is empty."""
        response = client.get("/api/categories")

        assert response.status_code == 200
        assert response.json() == []

    def test_list_categories(self, client: TestClient, sample_categories: list[Category]):
        """Test listing all categories."""
        response = client.get("/api/categories")

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 4
        assert all("id" in category for category in data)
        assert all("name" in category for category in data)

    # TODO: Uncomment these tests when get endpoint is implemented
    # def test_get_category(self, client: TestClient, sample_categories: list[Category]):
    #     """Test getting a specific category by ID."""
    #     category = sample_categories[0]
    #
    #     response = client.get(f"/api/categories/{category.id}")
    #
    #     assert response.status_code == 200
    #     data = response.json()
    #     assert data["id"] == category.id
    #     assert data["name"] == category.name
    #     assert data["description"] == category.description
    #
    # def test_get_category_not_found(self, client: TestClient):
    #     """Test getting a non-existent category."""
    #     response = client.get("/api/categories/99999")
    #
    #     assert response.status_code == 404
    #     assert "detail" in response.json()

    def test_create_category_minimal(self, client: TestClient):
        """Test creating a category with minimal required fields."""
        category_data = {
            "name": "New Category"
        }

        response = client.post("/api/categories", json=category_data)

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "New Category"
        assert data["id"] is not None
        assert data["description"] is None

    def test_create_category_full(self, client: TestClient):
        """Test creating a category with all fields."""
        category_data = {
            "name": "Beverages",
            "description": "Drinks and beverages"
        }

        response = client.post("/api/categories", json=category_data)

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Beverages"
        assert data["description"] == "Drinks and beverages"

    def test_create_category_duplicate_name(self, client: TestClient, sample_categories: list[Category]):
        """Test creating a category with duplicate name."""
        category_data = {
            "name": "Desserts"  # Already exists
        }

        response = client.post("/api/categories", json=category_data)

        assert response.status_code == 400
        assert "detail" in response.json()

    def test_create_category_missing_name(self, client: TestClient):
        """Test creating a category without required name."""
        category_data = {
            "description": "Missing name"
        }

        response = client.post("/api/categories", json=category_data)

        assert response.status_code == 422  # Validation error

    # TODO: Uncomment these tests when update endpoint is implemented
    # def test_update_category(self, client: TestClient, sample_categories: list[Category]):
    #     """Test updating a category."""
    #     category = sample_categories[0]
    #     update_data = {
    #         "name": "Updated Desserts",
    #         "description": "Updated description"
    #     }
    #
    #     response = client.put(f"/api/categories/{category.id}", json=update_data)
    #
    #     assert response.status_code == 200
    #     data = response.json()
    #     assert data["name"] == "Updated Desserts"
    #     assert data["description"] == "Updated description"
    #
    # def test_update_category_name_only(self, client: TestClient, sample_categories: list[Category]):
    #     """Test updating only the category name."""
    #     category = sample_categories[0]
    #     original_description = category.description
    #     update_data = {
    #         "name": "New Desserts Name"
    #     }
    #
    #     response = client.put(f"/api/categories/{category.id}", json=update_data)
    #
    #     assert response.status_code == 200
    #     data = response.json()
    #     assert data["name"] == "New Desserts Name"
    #     assert data["description"] == original_description
    #
    # def test_update_category_not_found(self, client: TestClient):
    #     """Test updating a non-existent category."""
    #     update_data = {"name": "Updated"}
    #
    #     response = client.put("/api/categories/99999", json=update_data)
    #
    #     assert response.status_code == 404
    #
    # def test_update_category_duplicate_name(self, client: TestClient, sample_categories: list[Category]):
    #     """Test updating a category with a name that already exists."""
    #     category = sample_categories[0]
    #     update_data = {
    #         "name": "Main Course"  # Already exists as another category
    #     }
    #
    #     response = client.put(f"/api/categories/{category.id}", json=update_data)
    #
    #     assert response.status_code == 400
    #     assert "detail" in response.json()
    #
    # TODO: Uncomment these tests when delete endpoint is implemented
    # def test_delete_category(self, client: TestClient, sample_categories: list[Category]):
    #     """Test deleting a category."""
    #     category = sample_categories[0]
    #     category_id = category.id
    #
    #     response = client.delete(f"/api/categories/{category_id}")
    #
    #     assert response.status_code == 204
    #
    #     # Verify category is deleted
    #     get_response = client.get(f"/api/categories/{category_id}")
    #     assert get_response.status_code == 404
    #
    # def test_delete_category_not_found(self, client: TestClient):
    #     """Test deleting a non-existent category."""
    #     response = client.delete("/api/categories/99999")
    #
    #     assert response.status_code == 404

    def test_category_validation_empty_name(self, client: TestClient):
        """Test that empty category name is rejected."""
        category_data = {
            "name": ""
        }

        response = client.post("/api/categories", json=category_data)

        assert response.status_code == 422

    def test_category_validation_name_too_long(self, client: TestClient):
        """Test that category name exceeding max length is rejected."""
        category_data = {
            "name": "x" * 101  # Max length is 100
        }

        response = client.post("/api/categories", json=category_data)

        assert response.status_code == 422
