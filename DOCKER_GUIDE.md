# Docker Compose Guide

This guide will help you run the Recipe Manager application using Docker Compose with hot-reload enabled for development.

## Prerequisites

- Docker Desktop installed (includes Docker Compose V2)
- No need to install Python, Node.js, or PostgreSQL locally

## Quick Start

### 1. Initial Setup

Copy the environment file:
```bash
cp .env.example .env
```

The default values in `.env` are already configured for Docker Compose, so no changes are needed unless you want to customize them.

### 2. Start All Services

```bash
docker compose up
```

Or run in detached mode (background):
```bash
docker compose up -d
```

This will:
- Start PostgreSQL database on port 5432
- Start FastAPI backend on port 8000
- Start Next.js frontend on port 3000
- Set up networking between all services
- Enable hot-reload for both backend and frontend

### 3. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

### 4. Initialize the Database

On first run, you need to create the database tables. Open a new terminal and run:

```bash
# Access the backend container
docker compose exec backend bash

# Run Alembic migrations
alembic upgrade head

# Exit the container
exit
```

## Hot-Reload Development

### Backend Hot-Reload

The backend uses Uvicorn's `--reload` flag. Any changes to Python files will automatically restart the server:

1. Edit any file in `backend/` directory
2. Save the file
3. Watch the backend container logs to see it reload
4. Changes are immediately available at http://localhost:8000

### Frontend Hot-Reload

The frontend uses Next.js dev server with `WATCHPACK_POLLING=true` for Docker compatibility:

1. Edit any file in `frontend/` directory
2. Save the file
3. Browser will automatically refresh (Fast Refresh)
4. Changes are immediately visible at http://localhost:3000

## Useful Commands

### View Logs

```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f backend
docker compose logs -f frontend
docker compose logs -f db
```

### Stop Services

```bash
# Stop all services (preserves data)
docker compose down

# Stop and remove volumes (deletes database data)
docker compose down -v
```

### Restart Services

```bash
# Restart all services
docker compose restart

# Restart specific service
docker compose restart backend
```

### Rebuild Containers

If you change Dockerfile or dependencies:

```bash
# Rebuild and restart
docker compose up --build

# Force rebuild
docker compose build --no-cache
docker compose up
```

### Execute Commands in Containers

```bash
# Backend container
docker compose exec backend bash
docker compose exec backend python main.py

# Frontend container
docker compose exec frontend sh
docker compose exec frontend npm run lint

# Database
docker compose exec db psql -U recipe_user -d recipe_db
```

### Check Service Health

```bash
# View container status and health
docker compose ps

# Check specific service logs
docker compose logs backend | grep -i health
```

## Service Details

### PostgreSQL (db)

- **Image**: postgres:15-alpine
- **Port**: 5432
- **Volume**: `postgres_data` (persistent storage)
- **Health Check**: Runs `pg_isready` every 10 seconds
- **Environment Variables**:
  - `POSTGRES_DB`: Database name
  - `POSTGRES_USER`: Database user
  - `POSTGRES_PASSWORD`: Database password

### FastAPI Backend

- **Build**: `./backend/Dockerfile`
- **Port**: 8000
- **Hot-Reload**: Enabled via `--reload` flag
- **Health Check**: Curls `/health` endpoint every 10 seconds
- **Depends On**: Database (waits for healthy status)
- **Volume Mounts**:
  - `./backend:/app` - Your source code (hot-reload)

### Next.js Frontend

- **Build**: `./frontend/Dockerfile`
- **Port**: 3000
- **Hot-Reload**: Enabled via `npm run dev` + `WATCHPACK_POLLING`
- **Health Check**: Curls root endpoint every 30 seconds
- **Depends On**: Backend (waits for healthy status)
- **Volume Mounts**:
  - `./frontend:/app` - Your source code (hot-reload)
  - `/app/node_modules` - Preserves installed packages
  - `/app/.next` - Preserves Next.js build cache

## Network Configuration

All services run on a custom network named `recipe_network`:
- Services communicate using service names as hostnames
- Backend connects to database at `db:5432`
- Frontend connects to backend at `backend:8000` (internal) or `localhost:8000` (from browser)

## Environment Variables

### For Docker Compose

Edit `.env` file in the project root:

```env
DB_NAME=recipe_db
DB_USER=recipe_user
DB_PASSWORD=recipe_password
DB_PORT=5432
ENVIRONMENT=development
NODE_ENV=development
```

### Service-Specific Variables

**Backend** (automatically set in docker-compose.yml):
- `DB_HOST=db` - Database hostname (service name)
- `DB_PORT=5432`
- `DB_NAME`, `DB_USER`, `DB_PASSWORD` - From .env file
- `ENVIRONMENT` - Development/production

**Frontend** (automatically set in docker-compose.yml):
- `NEXT_PUBLIC_API_URL=http://localhost:8000` - Backend API URL
- `NODE_ENV` - Development/production
- `WATCHPACK_POLLING=true` - Enable hot-reload in Docker

## Troubleshooting

### Services Won't Start

```bash
# Check logs
docker compose logs

# Check if ports are in use
lsof -i :3000
lsof -i :8000
lsof -i :5432
```

### Hot-Reload Not Working

**Backend:**
- Check logs: `docker compose logs backend`
- Verify volume mount: `docker compose exec backend ls -la /app`
- Ensure Uvicorn is running with `--reload` flag

**Frontend:**
- Check logs: `docker compose logs frontend`
- Verify `WATCHPACK_POLLING=true` is set
- Try restarting: `docker compose restart frontend`

### Database Connection Issues

```bash
# Check database health
docker compose ps db

# Test connection
docker compose exec backend python -c "from database import engine; engine.connect(); print('Connected!')"

# View database logs
docker compose logs db
```

### Clean Slate Restart

```bash
# Stop everything and remove volumes
docker compose down -v

# Remove all containers and images
docker compose down --rmi all -v

# Rebuild from scratch
docker compose build --no-cache
docker compose up
```

### Permission Issues

If you encounter permission issues with volumes:

```bash
# Fix backend permissions
docker compose exec backend chown -R $(id -u):$(id -g) /app

# Fix frontend permissions
docker compose exec frontend chown -R node:node /app
```

## Production Considerations

This setup is optimized for development with hot-reload. For production:

1. Remove volume mounts (use COPY in Dockerfile)
2. Change command from `--reload` to production server
3. Use production build for Next.js (`npm run build && npm run start`)
4. Add proper secrets management
5. Use environment-specific docker-compose files
6. Configure proper logging and monitoring
7. Use production-grade database settings

## Testing the Setup

After starting all services, run this test script:

```bash
# Test backend
curl http://localhost:8000/health

# Test API
curl http://localhost:8000/api/categories

# Test frontend (should return HTML)
curl http://localhost:3000
```

Or use the testing guide in `TESTING.md` for comprehensive testing.

## Additional Resources

- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Next.js Docker Documentation](https://nextjs.org/docs/deployment#docker-image)
- [FastAPI Docker Documentation](https://fastapi.tiangolo.com/deployment/docker/)
