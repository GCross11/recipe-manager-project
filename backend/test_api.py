"""
Test script for Recipe Manager API endpoints.

This script demonstrates all API endpoints and their usage.
Make sure the database is running before executing this script.

Usage:
    python test_api.py
"""

import requests
import json
from pprint import pprint

BASE_URL = "http://localhost:8000"


def print_response(title, response):
    """Pretty print API response."""
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    print(f"Status Code: {response.status_code}")
    try:
        print("Response Body:")
        pprint(response.json(), indent=2)
    except:
        print(response.text)


def test_health_check():
    """Test health check endpoint."""
    response = requests.get(f"{BASE_URL}/health")
    print_response("Health Check", response)
    return response.status_code == 200


def test_create_categories():
    """Test creating categories."""
    categories = [
        {"name": "Desserts", "description": "Sweet treats and desserts"},
        {"name": "Main Course", "description": "Primary dinner dishes"},
        {"name": "Appetizers", "description": "Starters and small plates"},
    ]

    category_ids = []
    for category in categories:
        response = requests.post(
            f"{BASE_URL}/api/categories",
            json=category
        )
        print_response(f"Create Category: {category['name']}", response)
        if response.status_code == 201:
            category_ids.append(response.json()["id"])

    return category_ids


def test_list_categories():
    """Test listing all categories."""
    response = requests.get(f"{BASE_URL}/api/categories")
    print_response("List All Categories", response)
    return response.json() if response.status_code == 200 else []


def test_create_recipe(category_ids):
    """Test creating a recipe."""
    recipe = {
        "title": "Chocolate Chip Cookies",
        "description": "Classic homemade chocolate chip cookies",
        "instructions": "1. Preheat oven to 375°F\n2. Mix dry ingredients\n3. Cream butter and sugars\n4. Combine wet and dry ingredients\n5. Fold in chocolate chips\n6. Bake for 10-12 minutes",
        "prep_time": 15,
        "cook_time": 12,
        "servings": 24,
        "category_ids": [category_ids[0]] if category_ids else [],
        "ingredients": [
            {"name": "all-purpose flour", "amount": "2.25", "unit": "cups"},
            {"name": "baking soda", "amount": "1", "unit": "teaspoon"},
            {"name": "salt", "amount": "1", "unit": "teaspoon"},
            {"name": "butter", "amount": "1", "unit": "cup"},
            {"name": "granulated sugar", "amount": "0.75", "unit": "cup"},
            {"name": "brown sugar", "amount": "0.75", "unit": "cup"},
            {"name": "vanilla extract", "amount": "1", "unit": "teaspoon"},
            {"name": "eggs", "amount": "2", "unit": "large"},
            {"name": "chocolate chips", "amount": "2", "unit": "cups"}
        ]
    }

    response = requests.post(f"{BASE_URL}/api/recipes", json=recipe)
    print_response("Create Recipe", response)
    return response.json()["id"] if response.status_code == 201 else None


def test_list_recipes():
    """Test listing all recipes."""
    response = requests.get(f"{BASE_URL}/api/recipes")
    print_response("List All Recipes", response)
    return response.json() if response.status_code == 200 else []


def test_list_recipes_by_category(category_id):
    """Test filtering recipes by category."""
    response = requests.get(f"{BASE_URL}/api/recipes?category_id={category_id}")
    print_response(f"List Recipes - Category ID {category_id}", response)


def test_get_recipe(recipe_id):
    """Test getting a specific recipe."""
    response = requests.get(f"{BASE_URL}/api/recipes/{recipe_id}")
    print_response(f"Get Recipe ID {recipe_id}", response)


def test_update_recipe(recipe_id):
    """Test updating a recipe."""
    update_data = {
        "title": "Best Chocolate Chip Cookies Ever!",
        "prep_time": 20,
        "servings": 30
    }

    response = requests.put(
        f"{BASE_URL}/api/recipes/{recipe_id}",
        json=update_data
    )
    print_response(f"Update Recipe ID {recipe_id}", response)


def test_delete_recipe(recipe_id):
    """Test deleting a recipe."""
    response = requests.delete(f"{BASE_URL}/api/recipes/{recipe_id}")
    print_response(f"Delete Recipe ID {recipe_id}", response)


def test_error_cases():
    """Test error handling."""
    print("\n" + "="*60)
    print("TESTING ERROR CASES")
    print("="*60)

    # Test 404 - Recipe not found
    response = requests.get(f"{BASE_URL}/api/recipes/99999")
    print_response("404 Error - Recipe Not Found", response)

    # Test 400 - Duplicate category
    response = requests.post(
        f"{BASE_URL}/api/categories",
        json={"name": "Desserts", "description": "Duplicate"}
    )
    print_response("400 Error - Duplicate Category", response)

    # Test 400 - Invalid category ID
    response = requests.post(
        f"{BASE_URL}/api/recipes",
        json={
            "title": "Test Recipe",
            "instructions": "Test",
            "category_ids": [99999]
        }
    )
    print_response("400 Error - Invalid Category ID", response)

    # Test 422 - Validation error
    response = requests.post(
        f"{BASE_URL}/api/recipes",
        json={"title": ""}  # Empty title
    )
    print_response("422 Error - Validation Error", response)


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("RECIPE MANAGER API TEST SUITE")
    print("="*60)

    # Check if API is healthy
    if not test_health_check():
        print("\n❌ API health check failed. Is the server running?")
        return

    print("\n✅ API is healthy!")

    # Test category endpoints
    print("\n\n" + "="*60)
    print("TESTING CATEGORY ENDPOINTS")
    print("="*60)

    category_ids = test_create_categories()
    categories = test_list_categories()

    # Test recipe endpoints
    print("\n\n" + "="*60)
    print("TESTING RECIPE ENDPOINTS")
    print("="*60)

    recipe_id = test_create_recipe(category_ids)

    if recipe_id:
        test_list_recipes()
        if category_ids:
            test_list_recipes_by_category(category_ids[0])
        test_get_recipe(recipe_id)
        test_update_recipe(recipe_id)

        # Test error cases before deleting
        test_error_cases()

        # Clean up - delete the test recipe
        test_delete_recipe(recipe_id)

    print("\n\n" + "="*60)
    print("✅ ALL TESTS COMPLETED!")
    print("="*60)
    print(f"\nAPI Documentation: {BASE_URL}/docs")
    print(f"Alternative Docs: {BASE_URL}/redoc")


if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to API server.")
        print("Make sure the server is running on http://localhost:8000")
    except Exception as e:
        print(f"\n❌ Error: {e}")
