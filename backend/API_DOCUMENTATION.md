# Recipe Manager API Documentation

## Overview

The Recipe Manager API is a RESTful API built with FastAPI for managing recipes, ingredients, and categories. It provides comprehensive CRUD operations with proper error handling and automatic API documentation.

## Base URL

```
http://localhost:8000
```

## Interactive Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Endpoints

### Health Check

#### GET `/health`

Check if the API is running.

**Response**: `200 OK`
```json
{
  "status": "healthy",
  "message": "API is running successfully"
}
```

---

### Categories

#### GET `/api/categories`

List all recipe categories.

**Response**: `200 OK`
```json
[
  {
    "id": 1,
    "name": "Desserts",
    "description": "Sweet treats and desserts"
  }
]
```

**Error Responses**:
- `500 Internal Server Error`: Database error

---

#### POST `/api/categories`

Create a new category.

**Request Body**:
```json
{
  "name": "Desserts",
  "description": "Sweet treats and desserts"
}
```

**Response**: `201 Created`
```json
{
  "id": 1,
  "name": "Desserts",
  "description": "Sweet treats and desserts"
}
```

**Error Responses**:
- `400 Bad Request`: Category name already exists
- `422 Unprocessable Entity`: Validation error (e.g., missing required fields)
- `500 Internal Server Error`: Database error

**Validation Rules**:
- `name`: Required, 1-100 characters, must be unique
- `description`: Optional

---

### Recipes

#### GET `/api/recipes`

List all recipes with optional category filtering.

**Query Parameters**:
- `category_id` (optional): Filter recipes by category ID

**Response**: `200 OK`
```json
[
  {
    "id": 1,
    "title": "Chocolate Chip Cookies",
    "description": "Classic homemade chocolate chip cookies",
    "instructions": "1. Preheat oven...",
    "prep_time": 15,
    "cook_time": 12,
    "servings": 24,
    "created_at": "2025-11-15T12:00:00Z",
    "updated_at": "2025-11-15T12:00:00Z",
    "categories": [
      {
        "id": 1,
        "name": "Desserts",
        "description": "Sweet treats and desserts"
      }
    ]
  }
]
```

**Examples**:
```bash
# List all recipes
curl http://localhost:8000/api/recipes

# Filter by category
curl http://localhost:8000/api/recipes?category_id=1
```

**Error Responses**:
- `500 Internal Server Error`: Database error

---

#### GET `/api/recipes/{id}`

Get detailed information about a specific recipe including ingredients.

**Response**: `200 OK`
```json
{
  "id": 1,
  "title": "Chocolate Chip Cookies",
  "description": "Classic homemade chocolate chip cookies",
  "instructions": "1. Preheat oven...",
  "prep_time": 15,
  "cook_time": 12,
  "servings": 24,
  "created_at": "2025-11-15T12:00:00Z",
  "updated_at": "2025-11-15T12:00:00Z",
  "categories": [
    {
      "id": 1,
      "name": "Desserts",
      "description": "Sweet treats and desserts"
    }
  ],
  "ingredients": [
    {
      "id": 1,
      "recipe_id": 1,
      "name": "all-purpose flour",
      "amount": "2.25",
      "unit": "cups"
    },
    {
      "id": 2,
      "recipe_id": 1,
      "name": "chocolate chips",
      "amount": "2",
      "unit": "cups"
    }
  ]
}
```

**Error Responses**:
- `404 Not Found`: Recipe does not exist
- `500 Internal Server Error`: Database error

---

#### POST `/api/recipes`

Create a new recipe with ingredients and categories.

**Request Body**:
```json
{
  "title": "Chocolate Chip Cookies",
  "description": "Classic homemade chocolate chip cookies",
  "instructions": "1. Preheat oven to 375°F\n2. Mix dry ingredients\n3. Cream butter and sugars\n4. Combine wet and dry ingredients\n5. Fold in chocolate chips\n6. Bake for 10-12 minutes",
  "prep_time": 15,
  "cook_time": 12,
  "servings": 24,
  "category_ids": [1],
  "ingredients": [
    {
      "name": "all-purpose flour",
      "amount": "2.25",
      "unit": "cups"
    },
    {
      "name": "chocolate chips",
      "amount": "2",
      "unit": "cups"
    }
  ]
}
```

**Response**: `201 Created`
```json
{
  "id": 1,
  "title": "Chocolate Chip Cookies",
  "description": "Classic homemade chocolate chip cookies",
  "instructions": "1. Preheat oven...",
  "prep_time": 15,
  "cook_time": 12,
  "servings": 24,
  "created_at": "2025-11-15T12:00:00Z",
  "updated_at": "2025-11-15T12:00:00Z",
  "categories": [...],
  "ingredients": [...]
}
```

**Error Responses**:
- `400 Bad Request`: Invalid category IDs provided
- `422 Unprocessable Entity`: Validation error
- `500 Internal Server Error`: Database error

**Validation Rules**:
- `title`: Required, 1-255 characters
- `description`: Optional
- `instructions`: Required, minimum 1 character
- `prep_time`: Optional, must be >= 0
- `cook_time`: Optional, must be >= 0
- `servings`: Optional, must be >= 1
- `category_ids`: Optional, list of valid category IDs
- `ingredients`: Optional, list of ingredients

---

#### PUT `/api/recipes/{id}`

Update an existing recipe. All fields are optional - only provided fields will be updated.

**Request Body** (all fields optional):
```json
{
  "title": "Best Chocolate Chip Cookies Ever!",
  "description": "Updated description",
  "instructions": "Updated instructions",
  "prep_time": 20,
  "cook_time": 15,
  "servings": 30,
  "category_ids": [1, 2],
  "ingredients": [
    {
      "name": "flour",
      "amount": "3",
      "unit": "cups"
    }
  ]
}
```

**Response**: `200 OK`
```json
{
  "id": 1,
  "title": "Best Chocolate Chip Cookies Ever!",
  ...
}
```

**Notes**:
- If `ingredients` is provided, all existing ingredients will be replaced
- If `category_ids` is provided, all existing categories will be replaced
- If a field is not provided, it remains unchanged

**Error Responses**:
- `404 Not Found`: Recipe does not exist
- `400 Bad Request`: Invalid category IDs provided
- `422 Unprocessable Entity`: Validation error
- `500 Internal Server Error`: Database error

---

#### DELETE `/api/recipes/{id}`

Delete a recipe and all its associated ingredients.

**Response**: `204 No Content`

**Error Responses**:
- `404 Not Found`: Recipe does not exist
- `500 Internal Server Error`: Database error

---

## Error Response Format

All error responses follow this structure:

```json
{
  "detail": "Error message describing what went wrong"
}
```

### Common HTTP Status Codes

- `200 OK`: Request succeeded
- `201 Created`: Resource created successfully
- `204 No Content`: Resource deleted successfully
- `400 Bad Request`: Invalid input data or business logic error
- `404 Not Found`: Resource not found
- `422 Unprocessable Entity`: Request validation failed
- `500 Internal Server Error`: Server/database error

---

## Database Transactions

All write operations (POST, PUT, DELETE) use database transactions with automatic rollback on errors, ensuring data consistency.

---

## Example Usage

### Using curl

```bash
# Create a category
curl -X POST "http://localhost:8000/api/categories" \
  -H "Content-Type: application/json" \
  -d '{"name": "Desserts", "description": "Sweet treats"}'

# List all recipes
curl http://localhost:8000/api/recipes

# Get a specific recipe
curl http://localhost:8000/api/recipes/1

# Create a recipe
curl -X POST "http://localhost:8000/api/recipes" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Recipe",
    "instructions": "Test instructions",
    "category_ids": [1],
    "ingredients": [{"name": "flour", "amount": "2", "unit": "cups"}]
  }'

# Update a recipe
curl -X PUT "http://localhost:8000/api/recipes/1" \
  -H "Content-Type: application/json" \
  -d '{"title": "Updated Title"}'

# Delete a recipe
curl -X DELETE "http://localhost:8000/api/recipes/1"
```

### Using Python

See `test_api.py` for comprehensive examples of using the API with Python's `requests` library.

---

## Testing

Run the test suite:

```bash
# Make sure the database and server are running
docker-compose up -d
python main.py

# In another terminal, run the tests
python test_api.py
```

---

## Development

### Starting the Server

```bash
cd backend
python main.py
```

The server will start on http://localhost:8000 with auto-reload enabled.

### Database Setup

```bash
# Start PostgreSQL with Docker
docker-compose up -d

# Run migrations
alembic upgrade head
```

---

## CORS Configuration

The API is configured to accept requests from:
- `http://localhost:3000` (Frontend)

CORS allows all HTTP methods and headers for the configured origins.
