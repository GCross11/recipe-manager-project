#!/bin/bash

echo "=========================================="
echo "Testing Backend API Endpoints"
echo "=========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if backend is running
echo "Checking if backend is accessible..."
if curl -s --head http://localhost:8000 > /dev/null; then
    echo -e "${GREEN}✓ Backend is running${NC}"
else
    echo -e "${RED}✗ Backend is not running${NC}"
    echo "Please start the backend first:"
    echo "  cd backend && python main.py"
    exit 1
fi

echo ""

# Test /health endpoint
echo "1. Testing /health endpoint:"
echo "   GET http://localhost:8000/health"
HEALTH_RESPONSE=$(curl -s http://localhost:8000/health)
if echo "$HEALTH_RESPONSE" | grep -q "healthy"; then
    echo -e "   ${GREEN}✓ Success${NC}"
    echo "$HEALTH_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$HEALTH_RESPONSE"
else
    echo -e "   ${RED}✗ Failed${NC}"
    echo "$HEALTH_RESPONSE"
fi

echo ""

# Test / endpoint
echo "2. Testing / (root) endpoint:"
echo "   GET http://localhost:8000/"
ROOT_RESPONSE=$(curl -s http://localhost:8000/)
if echo "$ROOT_RESPONSE" | grep -q "Welcome"; then
    echo -e "   ${GREEN}✓ Success${NC}"
    echo "$ROOT_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$ROOT_RESPONSE"
else
    echo -e "   ${RED}✗ Failed${NC}"
    echo "$ROOT_RESPONSE"
fi

echo ""
echo "=========================================="
echo "Testing Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "  1. API Docs: http://localhost:8000/docs"
echo "  2. Start frontend: cd frontend && npm run dev"
echo "  3. Test integration: http://localhost:3000/test-api"
