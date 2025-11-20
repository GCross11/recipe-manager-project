# Database Schema

## Overview

The Recipe Manager uses PostgreSQL as its primary database with SQLAlchemy ORM for Python and migrations managed by Alembic.

## Entity Relationship Diagram

```
┌─────────────────────────────┐
│        Categories           │
├─────────────────────────────┤
│ PK  id: INTEGER             │
│     name: VARCHAR(100)      │◄────┐
│     description: TEXT       │     │
└─────────────────────────────┘     │
                                    │
                                    │ Many-to-Many
                                    │ (recipe_category)
                                    │
┌─────────────────────────────┐     │
│          Recipes            │     │
├─────────────────────────────┤     │
│ PK  id: INTEGER             │─────┘
│     title: VARCHAR(255)     │
│     description: TEXT       │
│     instructions: TEXT      │
│     prep_time: INTEGER      │
│     cook_time: INTEGER      │
│     servings: INTEGER       │
│     created_at: TIMESTAMP   │
│     updated_at: TIMESTAMP   │
└─────────────────────────────┘
         │
         │ One-to-Many
         │
         ▼
┌─────────────────────────────┐
│        Ingredients          │
├─────────────────────────────┤
│ PK  id: INTEGER             │
│ FK  recipe_id: INTEGER      │
│     name: VARCHAR(255)      │
│     amount: VARCHAR(50)     │
│     unit: VARCHAR(50)       │
└─────────────────────────────┘
```

## Tables

### recipes

Stores recipe information with metadata.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTO_INCREMENT | Unique identifier |
| title | VARCHAR(255) | NOT NULL, INDEXED | Recipe title/name |
| description | TEXT | NULLABLE | Short description |
| instructions | TEXT | NOT NULL | Step-by-step cooking instructions |
| prep_time | INTEGER | NULLABLE | Preparation time in minutes |
| cook_time | INTEGER | NULLABLE | Cooking time in minutes |
| servings | INTEGER | NULLABLE | Number of servings |
| created_at | TIMESTAMP | NOT NULL, DEFAULT NOW() | Creation timestamp |
| updated_at | TIMESTAMP | NOT NULL, DEFAULT NOW(), ON UPDATE NOW() | Last update timestamp |

**Indexes**:
- PRIMARY KEY on `id`
- INDEX on `title` for searching
- INDEX on `created_at` for sorting

**Relationships**:
- One-to-Many with `ingredients` (cascade delete)
- Many-to-Many with `categories` through `recipe_category`

### categories

Stores recipe categories for organization.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTO_INCREMENT | Unique identifier |
| name | VARCHAR(100) | NOT NULL, UNIQUE, INDEXED | Category name |
| description | TEXT | NULLABLE | Category description |

**Indexes**:
- PRIMARY KEY on `id`
- UNIQUE INDEX on `name`
- INDEX on `name` for searching

**Relationships**:
- Many-to-Many with `recipes` through `recipe_category`

### ingredients

Stores ingredient information for each recipe.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTO_INCREMENT | Unique identifier |
| recipe_id | INTEGER | FOREIGN KEY, NOT NULL, INDEXED | Reference to recipe |
| name | VARCHAR(255) | NOT NULL | Ingredient name |
| amount | VARCHAR(50) | NULLABLE | Quantity (e.g., "2", "1.5") |
| unit | VARCHAR(50) | NULLABLE | Unit of measurement (e.g., "cups", "tsp") |

**Indexes**:
- PRIMARY KEY on `id`
- FOREIGN KEY INDEX on `recipe_id`

**Constraints**:
- FOREIGN KEY `recipe_id` REFERENCES `recipes(id)` ON DELETE CASCADE

### recipe_category (Junction Table)

Many-to-many relationship between recipes and categories.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| recipe_id | INTEGER | FOREIGN KEY, PRIMARY KEY | Reference to recipe |
| category_id | INTEGER | FOREIGN KEY, PRIMARY KEY | Reference to category |

**Constraints**:
- PRIMARY KEY on (`recipe_id`, `category_id`)
- FOREIGN KEY `recipe_id` REFERENCES `recipes(id)` ON DELETE CASCADE
- FOREIGN KEY `category_id` REFERENCES `categories(id)` ON DELETE CASCADE

## Data Flow

### Creating a Recipe

```
1. User submits recipe data
   ├─> Validate recipe fields (title, instructions required)
   ├─> Validate category_ids exist
   └─> Validate ingredient data

2. Create Recipe record
   └─> Get auto-generated recipe.id

3. Create Ingredient records
   └─> Link each ingredient to recipe.id

4. Create recipe_category associations
   └─> Link recipe to categories

5. Commit transaction
   └─> Return complete recipe with relationships
```

### Updating a Recipe

```
1. Fetch existing recipe
   └─> Return 404 if not found

2. Update basic fields
   └─> Only update provided fields

3. Update categories (if provided)
   ├─> Remove existing associations
   └─> Create new associations

4. Update ingredients (if provided)
   ├─> Delete existing ingredients
   └─> Create new ingredients

5. Update updated_at timestamp
   └─> Automatic via ON UPDATE trigger

6. Commit transaction
   └─> Return updated recipe
```

### Deleting a Recipe

```
1. Fetch existing recipe
   └─> Return 404 if not found

2. Delete recipe record
   ├─> CASCADE deletes ingredients
   └─> CASCADE deletes recipe_category associations

3. Commit transaction
   └─> Return 204 No Content
```

## Sample Data

### Sample Categories
```sql
INSERT INTO categories (name, description) VALUES
  ('Desserts', 'Sweet treats and desserts'),
  ('Main Course', 'Main dishes and entrees'),
  ('Appetizers', 'Starters and appetizers'),
  ('Breakfast', 'Morning meals'),
  ('Vegetarian', 'Vegetarian dishes');
```

### Sample Recipe
```sql
-- Insert recipe
INSERT INTO recipes (title, description, instructions, prep_time, cook_time, servings)
VALUES (
  'Chocolate Chip Cookies',
  'Classic homemade chocolate chip cookies',
  '1. Preheat oven to 375°F. 2. Mix butter and sugars. 3. Add eggs and vanilla. 4. Mix in flour and chocolate chips. 5. Bake for 10-12 minutes.',
  15,
  12,
  24
);

-- Insert ingredients (assuming recipe_id = 1)
INSERT INTO ingredients (recipe_id, name, amount, unit) VALUES
  (1, 'all-purpose flour', '2', 'cups'),
  (1, 'butter', '1', 'cup'),
  (1, 'sugar', '1', 'cup'),
  (1, 'chocolate chips', '2', 'cups');

-- Link to categories (assuming recipe_id = 1, category_id = 1)
INSERT INTO recipe_category (recipe_id, category_id) VALUES (1, 1);
```

## Migration Commands

### Create a New Migration

```bash
cd backend
alembic revision --autogenerate -m "Description of changes"
```

### Apply Migrations

```bash
# Upgrade to latest version
alembic upgrade head

# Upgrade to specific version
alembic upgrade <revision_id>

# Downgrade one version
alembic downgrade -1

# Show current version
alembic current

# Show migration history
alembic history
```

### Rollback Migrations

```bash
# Rollback to previous version
alembic downgrade -1

# Rollback to specific version
alembic downgrade <revision_id>

# Rollback all migrations
alembic downgrade base
```

## Database Connection

### Connection String Format

```
postgresql+psycopg://{user}:{password}@{host}:{port}/{database}
```

### Example Connections

**Development (Local)**:
```python
DATABASE_URL = "postgresql+psycopg://recipe_user:recipe_password@localhost:5432/recipe_db"
```

**Development (Docker)**:
```python
DATABASE_URL = "postgresql+psycopg://recipe_user:recipe_password@db:5432/recipe_db"
```

**Test (SQLite in-memory)**:
```python
TEST_DATABASE_URL = "sqlite:///:memory:"
```

## Performance Considerations

### Indexes

Current indexes optimize for:
- **Searching recipes by title**: INDEX on `recipes.title`
- **Sorting recipes by date**: INDEX on `recipes.created_at`
- **Looking up categories by name**: UNIQUE INDEX on `categories.name`
- **Finding ingredients by recipe**: FOREIGN KEY INDEX on `ingredients.recipe_id`

### Query Optimization

1. **Eager Loading**: Use `joinedload` for relationships to avoid N+1 queries
   ```python
   recipes = db.query(Recipe).options(
       joinedload(Recipe.ingredients),
       joinedload(Recipe.categories)
   ).all()
   ```

2. **Filtering**: Leverage indexes for WHERE clauses
   ```python
   # Uses index on title
   recipes = db.query(Recipe).filter(Recipe.title.like('%cookie%')).all()
   ```

3. **Pagination**: Implement limit/offset for large datasets
   ```python
   recipes = db.query(Recipe).offset(0).limit(20).all()
   ```

### Connection Pooling

SQLAlchemy connection pool settings in `database.py`:
```python
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,   # Verify connections before use
    pool_size=5,          # Maintain 5 connections
    max_overflow=10       # Allow 10 additional connections
)
```

## Backup and Restore

### Backup Database

```bash
# Full backup
pg_dump -h localhost -U recipe_user recipe_db > backup.sql

# Backup with compression
pg_dump -h localhost -U recipe_user recipe_db | gzip > backup.sql.gz

# Backup specific tables
pg_dump -h localhost -U recipe_user -t recipes -t ingredients recipe_db > backup.sql
```

### Restore Database

```bash
# Restore from backup
psql -h localhost -U recipe_user recipe_db < backup.sql

# Restore from compressed backup
gunzip -c backup.sql.gz | psql -h localhost -U recipe_user recipe_db
```

### Docker Database Backup

```bash
# Backup from Docker container
docker exec recipe_db pg_dump -U recipe_user recipe_db > backup.sql

# Restore to Docker container
docker exec -i recipe_db psql -U recipe_user recipe_db < backup.sql
```

## Generating Visual Diagrams

### Using dbdiagram.io

1. Go to https://dbdiagram.io/
2. Paste the following DBML:

```dbml
Table recipes {
  id integer [primary key, increment]
  title varchar(255) [not null]
  description text
  instructions text [not null]
  prep_time integer
  cook_time integer
  servings integer
  created_at timestamp [not null, default: `now()`]
  updated_at timestamp [not null, default: `now()`]
}

Table categories {
  id integer [primary key, increment]
  name varchar(100) [not null, unique]
  description text
}

Table ingredients {
  id integer [primary key, increment]
  recipe_id integer [not null]
  name varchar(255) [not null]
  amount varchar(50)
  unit varchar(50)
}

Table recipe_category {
  recipe_id integer [primary key]
  category_id integer [primary key]
}

Ref: ingredients.recipe_id > recipes.id [delete: cascade]
Ref: recipe_category.recipe_id > recipes.id [delete: cascade]
Ref: recipe_category.category_id > categories.id [delete: cascade]
```

### Using SQLAlchemy to Generate ERD

```bash
# Install required packages
pip install eralchemy2

# Generate PNG diagram
eralchemy2 -i "postgresql+psycopg://recipe_user:recipe_password@localhost:5432/recipe_db" -o schema.png

# Generate PDF diagram
eralchemy2 -i "postgresql+psycopg://recipe_user:recipe_password@localhost:5432/recipe_db" -o schema.pdf
```

## Database Utilities

### Check Connection

```python
from database import engine

try:
    with engine.connect() as conn:
        result = conn.execute("SELECT version()")
        print(f"Connected to: {result.fetchone()[0]}")
except Exception as e:
    print(f"Connection failed: {e}")
```

### View All Tables

```sql
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public';
```

### View Table Structure

```sql
\d+ recipes
\d+ categories
\d+ ingredients
\d+ recipe_category
```

## Troubleshooting

### Common Issues

**Connection Refused**:
```bash
# Check if PostgreSQL is running
pg_isready -h localhost -p 5432

# Check Docker container
docker ps | grep recipe_db
```

**Migration Conflicts**:
```bash
# Check current version
alembic current

# View migration history
alembic history

# Reset to specific version
alembic downgrade <revision_id>
alembic upgrade head
```

**Foreign Key Violations**:
- Ensure referenced records exist before creating associations
- Use CASCADE DELETE for automatic cleanup

## Security Considerations

1. **SQL Injection**: SQLAlchemy ORM prevents SQL injection by default
2. **Parameterized Queries**: Always use bound parameters, never string concatenation
3. **Connection Credentials**: Store in environment variables, never in code
4. **Database User Permissions**: Use principle of least privilege
5. **SSL/TLS**: Enable for production connections

## Resources

- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [SQLAlchemy ORM](https://docs.sqlalchemy.org/en/14/orm/)
- [Alembic Migrations](https://alembic.sqlalchemy.org/)
- [psycopg3 Documentation](https://www.psycopg.org/psycopg3/docs/)
