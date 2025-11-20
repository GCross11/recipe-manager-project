# Automated Testing Guide

This document provides comprehensive information about automated testing in the Recipe Manager application.

## Table of Contents

- [Overview](#overview)
- [Backend Testing](#backend-testing)
- [Frontend Testing](#frontend-testing)
- [Running Tests](#running-tests)
- [Test Coverage](#test-coverage)
- [Writing Tests](#writing-tests)

## Overview

The application uses different testing frameworks for backend and frontend:

- **Backend**: pytest with FastAPI TestClient
- **Frontend**: Jest with React Testing Library

Both test suites include:
- Unit tests
- Integration tests
- API mocking
- Test fixtures and utilities

## Backend Testing

### Technology Stack

- **pytest**: Python testing framework
- **pytest-cov**: Coverage reporting
- **pytest-asyncio**: Async test support
- **httpx**: HTTP client for FastAPI testing
- **SQLite in-memory**: Test database

### Test Structure

```
backend/
├── conftest.py              # Shared fixtures and configuration
├── pytest.ini               # Pytest configuration
├── tests/
│   ├── __init__.py
│   ├── test_crud_recipes.py       # Unit tests for Recipe CRUD
│   ├── test_crud_categories.py    # Unit tests for Category CRUD
│   ├── test_api_recipes.py        # Integration tests for Recipe API
│   └── test_api_categories.py     # Integration tests for Category API
└── requirements.txt         # Includes test dependencies
```

### Test Fixtures

Defined in `conftest.py`:

- `db_session`: Creates a fresh test database for each test
- `client`: FastAPI TestClient with test database
- `sample_categories`: Pre-populated category data
- `sample_recipe`: A single recipe with ingredients
- `sample_recipes`: Multiple recipes for list operations

### Running Backend Tests

```bash
# Run all tests
make test-backend

# Or directly with pytest
cd backend
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/test_crud_recipes.py

# Run specific test
pytest tests/test_crud_recipes.py::TestRecipeCRUD::test_create_recipe

# Run tests with specific marker
pytest -m unit          # Run only unit tests
pytest -m integration   # Run only integration tests
```

### Test Categories

Tests are marked with custom markers:

- `@pytest.mark.unit`: Unit tests for database operations
- `@pytest.mark.integration`: Integration tests for API endpoints
- `@pytest.mark.slow`: Slow-running tests

### Example Backend Test

```python
@pytest.mark.unit
def test_create_recipe(db_session: Session, sample_categories: list[Category]):
    """Test creating a new recipe."""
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

    assert recipe.id is not None
    assert recipe.title == "Test Recipe"
```

## Frontend Testing

### Technology Stack

- **Jest**: JavaScript testing framework
- **React Testing Library**: React component testing
- **@testing-library/user-event**: User interaction simulation
- **@testing-library/jest-dom**: Custom Jest matchers

### Test Structure

```
frontend/
├── jest.config.js           # Jest configuration
├── jest.setup.js            # Global test setup
├── __tests__/
│   └── components/
│       ├── Button.test.tsx         # Component rendering tests
│       ├── RecipeCard.test.tsx     # Props and conditional rendering
│       └── RecipeForm.test.tsx     # Form validation and API mocking
└── package.json             # Includes test scripts
```

### Test Configuration

**jest.config.js** configures:
- Next.js integration
- TypeScript support
- Module path aliases (`@/`)
- Coverage collection
- Test environment (jsdom)

**jest.setup.js** provides:
- React Testing Library matchers
- Next.js router mocks
- Window API mocks (matchMedia, IntersectionObserver)

### Running Frontend Tests

```bash
# Run all tests
make test-frontend

# Or with npm
cd frontend
npm test

# Run in watch mode
npm run test:watch

# Run with coverage
npm run test:coverage

# Run specific test file
npm test Button.test.tsx

# Update snapshots
npm test -- -u
```

### Test Patterns

#### 1. Component Rendering

```typescript
it('renders button with text', () => {
  render(<Button>Click me</Button>)

  const button = screen.getByRole('button', { name: /click me/i })
  expect(button).toBeInTheDocument()
})
```

#### 2. User Interactions

```typescript
it('calls onClick handler when clicked', async () => {
  const handleClick = jest.fn()
  const user = userEvent.setup()

  render(<Button onClick={handleClick}>Click me</Button>)

  const button = screen.getByRole('button')
  await user.click(button)

  expect(handleClick).toHaveBeenCalledTimes(1)
})
```

#### 3. Form Validation

```typescript
it('requires recipe title', () => {
  render(<RecipeForm />)

  const titleInput = screen.getByLabelText(/recipe title/i)
  expect(titleInput).toBeRequired()
})
```

#### 4. API Mocking

```typescript
// Mock API module
jest.mock('@/lib/api', () => ({
  api: {
    getCategories: jest.fn(),
    createRecipe: jest.fn(),
  },
}))

// In test
it('loads categories on mount', async () => {
  (api.getCategories as jest.Mock).mockResolvedValue(mockCategories)

  render(<RecipeForm />)

  await waitFor(() => {
    expect(screen.getByText('Desserts')).toBeInTheDocument()
  })

  expect(api.getCategories).toHaveBeenCalledTimes(1)
})
```

#### 5. Async Testing

```typescript
it('displays error on submission failure', async () => {
  (api.createRecipe as jest.Mock).mockRejectedValue(
    new Error('Failed to create')
  )

  render(<RecipeForm />)

  // Fill form and submit...

  await waitFor(() => {
    expect(screen.getByText('Failed to create')).toBeInTheDocument()
  })
})
```

## Running All Tests

Use the Makefile targets to run tests easily:

```bash
# Backend tests
make test-backend

# Frontend tests
make test-frontend

# Run linters
make lint
```

## Test Coverage

### Backend Coverage

```bash
cd backend
pytest --cov=. --cov-report=html --cov-report=term
```

Coverage report will be generated in `backend/htmlcov/index.html`

### Frontend Coverage

```bash
cd frontend
npm run test:coverage
```

Coverage report will be generated in `frontend/coverage/lcov-report/index.html`

### Coverage Configuration

**Backend** (pytest.ini):
- Excludes: tests/, alembic/, __pycache__/, venv/

**Frontend** (jest.config.js):
- Includes: app/, components/, lib/
- Excludes: node_modules/, .next/, coverage/

## Writing Tests

### Backend Test Guidelines

1. **Use fixtures**: Leverage conftest.py fixtures for test data
2. **Test isolation**: Each test should be independent
3. **Clear naming**: Use descriptive test function names
4. **AAA pattern**: Arrange, Act, Assert
5. **Test edge cases**: Include boundary conditions

```python
def test_recipe_requires_title(db_session: Session):
    """Test that recipe requires a title."""
    # Arrange
    recipe = Recipe(instructions="Test instructions")
    db_session.add(recipe)

    # Act & Assert
    with pytest.raises(Exception):
        db_session.commit()

    db_session.rollback()
```

### Frontend Test Guidelines

1. **Query by role**: Use semantic queries (getByRole, getByLabelText)
2. **User perspective**: Test from the user's point of view
3. **Avoid implementation details**: Don't test internal state
4. **Mock external dependencies**: Mock API calls, routers, etc.
5. **Async handling**: Use waitFor for async operations

```typescript
// Good: Query by role
const button = screen.getByRole('button', { name: /submit/i })

// Avoid: Query by class name
const button = container.querySelector('.submit-button')
```

## Best Practices

### General

- Write tests as you develop features
- Aim for meaningful coverage, not 100% coverage
- Test behavior, not implementation
- Keep tests simple and focused
- Use descriptive test names

### Backend

- Use in-memory SQLite for speed
- Clean up database after each test
- Test both success and failure cases
- Validate error messages and status codes

### Frontend

- Test user interactions, not state
- Mock external dependencies
- Test accessibility (ARIA attributes)
- Use data-testid only as last resort

## Continuous Integration

Tests should be run in CI/CD pipeline:

```yaml
# Example GitHub Actions workflow
- name: Backend Tests
  run: |
    cd backend
    pip install -r requirements.txt
    pytest --cov

- name: Frontend Tests
  run: |
    cd frontend
    npm install
    npm test
```

## Troubleshooting

### Common Issues

**Backend:**
- Database connection errors: Using in-memory SQLite for tests (no config needed)
- Import errors: Ensure PYTHONPATH includes backend directory
- Fixture not found: Check conftest.py is in correct location

**Frontend:**
- Module not found: Check jest.config.js moduleNameMapper
- Timeout errors: Increase timeout in waitFor options
- Router mock issues: Check jest.setup.js router mock

### Debug Tips

**Backend:**
```bash
# Run with verbose output
pytest -vv

# Run with print statements visible
pytest -s

# Stop on first failure
pytest -x
```

**Frontend:**
```bash
# Run specific test with verbose output
npm test -- Button.test.tsx --verbose

# Debug specific test
node --inspect-brk node_modules/.bin/jest --runInBand Button.test.tsx
```

## Test Summary

### Backend Tests Created

1. **test_crud_recipes.py** (13 tests)
   - Create recipe with/without ingredients
   - Read single and multiple recipes
   - Filter recipes by category
   - Update recipe and categories
   - Delete recipe with cascade
   - Field validation tests
   - Timestamp tests

2. **test_crud_categories.py** (11 tests)
   - Create category with/without description
   - Read single and multiple categories
   - Update category
   - Delete category
   - Name uniqueness validation
   - Required field validation
   - Relationship tests

3. **test_api_recipes.py** (20 tests)
   - List recipes (empty and with data)
   - Filter by category
   - Get specific recipe
   - Create recipe (minimal and full)
   - Update recipe, categories, ingredients
   - Delete recipe
   - Validation tests
   - Error handling

4. **test_api_categories.py** (7 tests)
   - List categories
   - Create category
   - Duplicate name handling
   - Validation tests
   - Note: Update/delete endpoints not yet implemented

### Frontend Tests Created

1. **Button.test.tsx** (12 tests)
   - Render variants (primary, secondary, danger)
   - Render sizes (sm, md, lg)
   - Click interactions
   - Disabled state
   - Custom props and accessibility

2. **RecipeForm.test.tsx** (30 tests)
   - Form rendering
   - Category loading
   - Form validation
   - User interactions (typing, adding/removing ingredients, toggling categories)
   - Form submission (create and update)
   - Error handling
   - Loading states
   - API mocking

3. **RecipeCard.test.tsx** (20 tests)
   - Component rendering
   - Conditional rendering
   - Time calculations
   - Servings display
   - Styling and classes
   - Edge cases
   - Accessibility

**Total: 113 automated tests**

## Resources

### Backend Testing
- [pytest documentation](https://docs.pytest.org/)
- [FastAPI testing](https://fastapi.tiangolo.com/tutorial/testing/)
- [SQLAlchemy testing](https://docs.sqlalchemy.org/en/14/orm/session_transaction.html)

### Frontend Testing
- [Jest documentation](https://jestjs.io/docs/getting-started)
- [React Testing Library](https://testing-library.com/docs/react-testing-library/intro/)
- [Testing Library best practices](https://kentcdodds.com/blog/common-mistakes-with-react-testing-library)
- [Next.js testing](https://nextjs.org/docs/testing)
