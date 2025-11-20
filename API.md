# API Documentation

## Overview

The Recipe Manager API is built with FastAPI and provides RESTful endpoints for managing recipes, categories, and ingredients.

**Base URL**: `http://localhost:8000`
**Interactive Docs**: `http://localhost:8000/docs` (Swagger UI)
**Alternative Docs**: `http://localhost:8000/redoc` (ReDoc)

## Table of Contents

- [Authentication](#authentication)
- [Response Format](#response-format)
- [Error Handling](#error-handling)
- [Endpoints](#endpoints)
  - [Health & Info](#health--info)
  - [Recipes](#recipes)
  - [Categories](#categories)
- [Data Models](#data-models)
- [Status Codes](#status-codes)

## Authentication

Currently, the API does not require authentication. This can be added in future versions.

## Response Format

All API responses are returned in JSON format.

### Success Response
```json
{
  "id": 1,
  "title": "Chocolate Chip Cookies",
  "description": "Classic homemade cookies",
  ...
}
```

### Error Response
```json
{
  "detail": "Error message describing what went wrong"
}
```

### Validation Error Response
```json
{
  "detail": [
    {
      "loc": ["body", "title"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

## Error Handling

The API uses standard HTTP status codes to indicate success or failure:

- **2xx**: Success
- **4xx**: Client errors (bad request, not found, etc.)
- **5xx**: Server errors

Common error responses include:
- `400 Bad Request`: Invalid input data
- `404 Not Found`: Resource doesn't exist
- `422 Unprocessable Entity`: Validation error
- `500 Internal Server Error`: Server-side error

## Endpoints

### Health & Info

#### GET /health
Health check endpoint to verify the API is running.

**Response**: `200 OK`
```json
{
  "status": "healthy",
  "message": "API is running successfully"
}
```

#### GET /
Root endpoint with API information.

**Response**: `200 OK`
```json
{
  "message": "Welcome to Recipe Manager API",
  "docs": "/docs",
  "redoc": "/redoc",
  "health": "/health",
  "endpoints": {
    "categories": "/api/categories",
    "recipes": "/api/recipes"
  }
}
```

---

### Recipes

#### GET /api/recipes
List all recipes with optional filtering.

**Query Parameters**:
- `category_id` (optional, integer): Filter recipes by category ID

**Response**: `200 OK`
```json
[
  {
    "id": 1,
    "title": "Chocolate Chip Cookies",
    "description": "Classic homemade cookies",
    "instructions": "1. Preheat oven...",
    "prep_time": 15,
    "cook_time": 12,
    "servings": 24,
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z",
    "categories": [
      {
        "id": 1,
        "name": "Desserts",
        "description": "Sweet treats"
      }
    ]
  }
]
```

**Example**:
```bash
# Get all recipes
curl http://localhost:8000/api/recipes

# Filter by category
curl http://localhost:8000/api/recipes?category_id=1
```

#### GET /api/recipes/{id}
Get a specific recipe by ID with full details including ingredients.

**Path Parameters**:
- `id` (required, integer): Recipe ID

**Response**: `200 OK`
```json
{
  "id": 1,
  "title": "Chocolate Chip Cookies",
  "description": "Classic homemade cookies",
  "instructions": "1. Preheat oven to 375°F...",
  "prep_time": 15,
  "cook_time": 12,
  "servings": 24,
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z",
  "categories": [
    {
      "id": 1,
      "name": "Desserts",
      "description": "Sweet treats"
    }
  ],
  "ingredients": [
    {
      "id": 1,
      "recipe_id": 1,
      "name": "flour",
      "amount": "2",
      "unit": "cups"
    },
    {
      "id": 2,
      "recipe_id": 1,
      "name": "butter",
      "amount": "1",
      "unit": "cup"
    }
  ]
}
```

**Error Responses**:
- `404 Not Found`: Recipe doesn't exist

**Example**:
```bash
curl http://localhost:8000/api/recipes/1
```

#### POST /api/recipes
Create a new recipe with ingredients and categories.

**Request Body**:
```json
{
  "title": "Chocolate Chip Cookies",
  "description": "Classic homemade cookies",
  "instructions": "1. Preheat oven to 375°F. 2. Mix ingredients. 3. Bake.",
  "prep_time": 15,
  "cook_time": 12,
  "servings": 24,
  "category_ids": [1],
  "ingredients": [
    {
      "name": "flour",
      "amount": "2",
      "unit": "cups"
    },
    {
      "name": "butter",
      "amount": "1",
      "unit": "cup"
    }
  ]
}
```

**Required Fields**:
- `title` (string, 1-255 characters)
- `instructions` (string, min 1 character)

**Optional Fields**:
- `description` (string or null)
- `prep_time` (integer >= 0 or null)
- `cook_time` (integer >= 0 or null)
- `servings` (integer >= 1 or null)
- `category_ids` (array of integers, default: [])
- `ingredients` (array of ingredient objects, default: [])

**Response**: `201 Created`
```json
{
  "id": 1,
  "title": "Chocolate Chip Cookies",
  ...
}
```

**Error Responses**:
- `400 Bad Request`: Invalid category IDs
- `422 Unprocessable Entity`: Validation error

**Example**:
```bash
curl -X POST http://localhost:8000/api/recipes \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Chocolate Chip Cookies",
    "instructions": "Mix and bake",
    "category_ids": [1],
    "ingredients": [
      {"name": "flour", "amount": "2", "unit": "cups"}
    ]
  }'
```

#### PUT /api/recipes/{id}
Update an existing recipe.

**Path Parameters**:
- `id` (required, integer): Recipe ID

**Request Body** (all fields optional):
```json
{
  "title": "Updated Title",
  "description": "Updated description",
  "instructions": "Updated instructions",
  "prep_time": 20,
  "cook_time": 30,
  "servings": 4,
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
  "title": "Updated Title",
  ...
}
```

**Error Responses**:
- `404 Not Found`: Recipe doesn't exist
- `400 Bad Request`: Invalid category IDs
- `422 Unprocessable Entity`: Validation error

**Example**:
```bash
curl -X PUT http://localhost:8000/api/recipes/1 \
  -H "Content-Type: application/json" \
  -d '{"title": "Updated Title"}'
```

#### DELETE /api/recipes/{id}
Delete a recipe and all associated ingredients.

**Path Parameters**:
- `id` (required, integer): Recipe ID

**Response**: `204 No Content`

**Error Responses**:
- `404 Not Found`: Recipe doesn't exist

**Example**:
```bash
curl -X DELETE http://localhost:8000/api/recipes/1
```

---

### Categories

#### GET /api/categories
List all categories sorted by name.

**Response**: `200 OK`
```json
[
  {
    "id": 1,
    "name": "Desserts",
    "description": "Sweet treats and desserts"
  },
  {
    "id": 2,
    "name": "Main Course",
    "description": "Main dishes and entrees"
  }
]
```

**Example**:
```bash
curl http://localhost:8000/api/categories
```

#### POST /api/categories
Create a new category.

**Request Body**:
```json
{
  "name": "Breakfast",
  "description": "Morning meals and breakfast dishes"
}
```

**Required Fields**:
- `name` (string, 1-100 characters, must be unique)

**Optional Fields**:
- `description` (string or null)

**Response**: `201 Created`
```json
{
  "id": 5,
  "name": "Breakfast",
  "description": "Morning meals and breakfast dishes"
}
```

**Error Responses**:
- `400 Bad Request`: Category name already exists
- `422 Unprocessable Entity`: Validation error

**Example**:
```bash
curl -X POST http://localhost:8000/api/categories \
  -H "Content-Type: application/json" \
  -d '{"name": "Breakfast", "description": "Morning meals"}'
```

---

## Data Models

### Recipe
```typescript
{
  id: number                    // Auto-generated
  title: string                 // Required, 1-255 chars
  description: string | null    // Optional
  instructions: string          // Required, min 1 char
  prep_time: number | null      // Optional, >= 0 minutes
  cook_time: number | null      // Optional, >= 0 minutes
  servings: number | null       // Optional, >= 1
  created_at: string            // ISO 8601 datetime
  updated_at: string            // ISO 8601 datetime
  categories: Category[]        // Array of category objects
  ingredients: Ingredient[]     // Array of ingredient objects (only in detail view)
}
```

### Category
```typescript
{
  id: number                    // Auto-generated
  name: string                  // Required, 1-100 chars, unique
  description: string | null    // Optional
}
```

### Ingredient
```typescript
{
  id: number                    // Auto-generated
  recipe_id: number            // Foreign key to recipe
  name: string                 // Required, 1-255 chars
  amount: string | null        // Optional, e.g., "2", "1.5"
  unit: string | null          // Optional, e.g., "cups", "tsp"
}
```

### RecipeCreate (Request Body)
```typescript
{
  title: string                 // Required
  description?: string | null
  instructions: string          // Required
  prep_time?: number | null
  cook_time?: number | null
  servings?: number | null
  category_ids?: number[]       // Default: []
  ingredients?: {
    name: string
    amount?: string | null
    unit?: string | null
  }[]                           // Default: []
}
```

### RecipeUpdate (Request Body)
```typescript
{
  title?: string
  description?: string | null
  instructions?: string
  prep_time?: number | null
  cook_time?: number | null
  servings?: number | null
  category_ids?: number[]
  ingredients?: {
    name: string
    amount?: string | null
    unit?: string | null
  }[]
}
```

## Status Codes

| Code | Description |
|------|-------------|
| 200 OK | Successful GET/PUT request |
| 201 Created | Successful POST request |
| 204 No Content | Successful DELETE request |
| 400 Bad Request | Invalid input (e.g., duplicate name, invalid IDs) |
| 404 Not Found | Resource not found |
| 422 Unprocessable Entity | Validation error |
| 500 Internal Server Error | Server error |

## Examples

### Complete Recipe Workflow

```bash
# 1. Create a category
curl -X POST http://localhost:8000/api/categories \
  -H "Content-Type: application/json" \
  -d '{"name": "Desserts", "description": "Sweet treats"}'
# Response: {"id": 1, "name": "Desserts", "description": "Sweet treats"}

# 2. Create a recipe
curl -X POST http://localhost:8000/api/recipes \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Chocolate Chip Cookies",
    "description": "Classic homemade cookies",
    "instructions": "1. Preheat oven to 375°F. 2. Mix ingredients. 3. Bake for 10-12 minutes.",
    "prep_time": 15,
    "cook_time": 12,
    "servings": 24,
    "category_ids": [1],
    "ingredients": [
      {"name": "all-purpose flour", "amount": "2", "unit": "cups"},
      {"name": "butter", "amount": "1", "unit": "cup"},
      {"name": "sugar", "amount": "1", "unit": "cup"},
      {"name": "chocolate chips", "amount": "2", "unit": "cups"}
    ]
  }'
# Response: Recipe object with id: 1

# 3. Get the recipe
curl http://localhost:8000/api/recipes/1

# 4. List all recipes
curl http://localhost:8000/api/recipes

# 5. Filter recipes by category
curl http://localhost:8000/api/recipes?category_id=1

# 6. Update the recipe
curl -X PUT http://localhost:8000/api/recipes/1 \
  -H "Content-Type: application/json" \
  -d '{"prep_time": 20}'

# 7. Delete the recipe
curl -X DELETE http://localhost:8000/api/recipes/1
```

## Rate Limiting

Currently, there is no rate limiting implemented. This can be added in future versions using middleware.

## CORS

The API is configured to accept requests from:
- `http://localhost:3000` (Frontend development server)

Additional origins can be configured in `backend/main.py`.

## Pagination

Pagination is not currently implemented. All list endpoints return all records. This should be added for production use:

```python
# Future implementation example
GET /api/recipes?page=1&per_page=20
```

## Versioning

The API does not currently use versioning. For future versions, consider adding version prefixes:

```
/api/v1/recipes
/api/v2/recipes
```

## Additional Resources

- **Swagger UI**: http://localhost:8000/docs - Interactive API documentation
- **ReDoc**: http://localhost:8000/redoc - Alternative documentation format
- **OpenAPI JSON**: http://localhost:8000/openapi.json - Machine-readable API specification

## Support

For issues or questions:
- Check the interactive docs at `/docs`
- Review the test files in `backend/tests/`
- See `TESTING_AUTOMATED.md` for test examples
