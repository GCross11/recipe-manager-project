# FastAPI Backend

This is the FastAPI backend for the AI Dev Session project.

## Prerequisites

- Python 3.13+ (or Python 3.9+)
- pip (Python package installer)

## Setup Instructions

### 1. Create Virtual Environment

```bash
# Navigate to the backend directory
cd backend

# Create a virtual environment
python3 -m venv venv

# Activate the virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
# venv\Scripts\activate
```

### 2. Install Dependencies

```bash
# Make sure your virtual environment is activated
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Environment Configuration

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env with your actual configuration
# Update DATABASE_URL and other settings as needed
```

### 4. Run the Application

```bash
# Option 1: Using uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Option 2: Using the Python script
python main.py
```

The API will be available at:
- Main API: http://localhost:8000
- Interactive API docs (Swagger): http://localhost:8000/docs
- Alternative API docs (ReDoc): http://localhost:8000/redoc
- Health check: http://localhost:8000/health

## API Endpoints

### Health Check
- **GET** `/health` - Returns the health status of the API

### Root
- **GET** `/` - Returns basic API information and available endpoints

## CORS Configuration

The API is configured to accept requests from:
- `http://localhost:3000` (Frontend development server)

To modify CORS settings, update the `allow_origins` list in `main.py`.

## Development

### Hot Reload

The application runs with hot reload enabled by default during development. Any changes to the code will automatically restart the server.

### Deactivating Virtual Environment

When you're done working, deactivate the virtual environment:

```bash
deactivate
```

## Project Structure

```
backend/
├── main.py              # FastAPI application entry point
├── requirements.txt     # Python dependencies
├── .env.example        # Example environment variables
├── .env               # Local environment variables (not in git)
└── README.md          # This file
```

## Dependencies

- **FastAPI**: Modern, fast web framework for building APIs
- **Uvicorn**: ASGI server for running FastAPI
- **SQLAlchemy**: SQL toolkit and ORM
- **psycopg[binary]**: PostgreSQL adapter (psycopg3)
- **python-dotenv**: Environment variable management
- **Pydantic**: Data validation using Python type hints
- **pydantic-settings**: Settings management using Pydantic
