# Testing Guide

This guide will help you test both the backend and frontend to ensure they work correctly together.

## Prerequisites

- Python 3.9+ installed
- Node.js 18+ installed
- Two terminal windows (one for backend, one for frontend)

## Step 1: Test the Backend

### 1.1 Start the Backend

Open a terminal and run:

```bash
# Navigate to backend directory
cd backend

# Create and activate virtual environment (if not done already)
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies (if not done already)
pip install -r requirements.txt

# Create .env file (if not done already)
cp .env.example .env

# Start the backend
python main.py
```

You should see output like:
```
INFO:     Started server process [xxxxx]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 1.2 Test Backend Endpoints

Keep the backend running and open a new terminal window. Test the endpoints using `curl`:

#### Test Health Endpoint
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "message": "API is running successfully"
}
```

#### Test Root Endpoint
```bash
curl http://localhost:8000/
```

Expected response:
```json
{
  "message": "Welcome to AI Dev Session API",
  "docs": "/docs",
  "health": "/health"
}
```

#### Test Interactive API Docs
Open your browser and visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

You should see the interactive API documentation.

## Step 2: Test the Frontend

### 2.1 Start the Frontend

Open a **new terminal window** (keep the backend running) and run:

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies (if not done already)
npm install

# Start the development server
npm run dev
```

You should see output like:
```
  ▲ Next.js 16.0.1
  - Local:        http://localhost:3000
```

### 2.2 Test Frontend

Open your browser and visit:
- Main page: http://localhost:3000




You should see the Next.js application running.

## Step 3: Test Frontend-Backend Integration

### 3.1 Use the Test Page

With both the backend and frontend running:

1. Open your browser and visit: **http://localhost:3000/test-api**
2. Click the "Test Backend Connection" button
3. You should see a success message with the health status from the backend

If you see a success message, your frontend and backend are properly connected!

### 3.2 Manual Browser Test

You can also test the CORS configuration manually:

1. Open your browser's developer console (F12)
2. Go to the Console tab
3. Paste and run this code:

```javascript
fetch('http://localhost:8000/health')
  .then(response => response.json())
  .then(data => console.log('Success:', data))
  .catch(error => console.error('Error:', error));
```

You should see the health check response logged in the console.

## Troubleshooting

### Backend Issues

**Problem:** `ModuleNotFoundError: No module named 'fastapi'`
- **Solution:** Make sure you activated the virtual environment and installed dependencies:
  ```bash
  source venv/bin/activate  # On Windows: venv\Scripts\activate
  pip install -r requirements.txt
  ```

**Problem:** `Address already in use`
- **Solution:** Port 8000 is already in use. Either stop the other process or change the port in `.env`

### Frontend Issues

**Problem:** `npm: command not found`
- **Solution:** Install Node.js from https://nodejs.org/

**Problem:** `Port 3000 is already in use`
- **Solution:** Stop the other process or change the port:
  ```bash
  npm run dev -- -p 3001
  ```

### Integration Issues

**Problem:** CORS error when frontend tries to connect to backend
- **Solution:**
  1. Make sure backend is running on port 8000
  2. Make sure frontend is running on port 3000
  3. Check that CORS middleware in `backend/main.py` includes `http://localhost:3000`

**Problem:** `Failed to fetch` or `Network error`
- **Solution:**
  1. Verify backend is running: `curl http://localhost:8000/health`
  2. Check browser console for detailed error messages
  3. Make sure no firewall is blocking the connections

## Testing with Docker Compose (Optional)

If you prefer to use Docker:

```bash
# From the project root
docker-compose up

# In a new terminal, test the health endpoint
curl http://localhost:8000/health
```

Then visit http://localhost:3000 in your browser.

## Quick Test Script

Here's a quick bash script to test all endpoints:

```bash
#!/bin/bash

echo "Testing Backend Endpoints..."
echo ""

echo "1. Testing /health endpoint:"
curl -s http://localhost:8000/health | python3 -m json.tool
echo ""

echo "2. Testing / endpoint:"
curl -s http://localhost:8000/ | python3 -m json.tool
echo ""

echo "All tests completed!"
```

Save this as `test-backend.sh`, make it executable with `chmod +x test-backend.sh`, and run it with `./test-backend.sh`.

## Success Checklist

- [ ] Backend starts without errors
- [ ] `/health` endpoint returns `{"status": "healthy", ...}`
- [ ] `/` endpoint returns welcome message
- [ ] API docs are accessible at `/docs`
- [ ] Frontend starts without errors
- [ ] Frontend loads at http://localhost:3000
- [ ] Test page at http://localhost:3000/test-api works
- [ ] Frontend can successfully fetch data from backend
- [ ] No CORS errors in browser console

If all items are checked, your setup is working correctly!
