# Makefile for Recipe Manager Application
# This file provides convenient shortcuts for common development tasks

# Variables
DOCKER_COMPOSE = docker compose
# Use service names from docker-compose.yml (not container names)
BACKEND_SERVICE = backend
FRONTEND_SERVICE = frontend
DB_SERVICE = db

# Default target - show help
.DEFAULT_GOAL := help

# Phony targets (targets that don't represent actual files)
.PHONY: help setup install dev stop clean migrate test-backend test-frontend lint logs shell-backend shell-db

##@ General

help: ## Display this help message
	@echo "Recipe Manager - Available Make Targets"
	@echo ""
	@awk 'BEGIN {FS = ":.*##"; printf "Usage: make \033[36m<target>\033[0m\n"} /^[a-zA-Z_-]+:.*?##/ { printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2 } /^##@/ { printf "\n\033[1m%s\033[0m\n", substr($$0, 5) } ' $(MAKEFILE_LIST)

##@ Setup & Installation

setup: ## Initial project setup - create .env files and install dependencies
	@echo "Creating .env file from .env.example..."
	@if [ ! -f .env ]; then \
		cp .env.example .env; \
		echo "✓ Created .env file"; \
	else \
		echo "! .env file already exists, skipping..."; \
	fi
	@echo ""
	@echo "Creating backend/.env file from backend/.env.example..."
	@if [ ! -f backend/.env ]; then \
		cp backend/.env.example backend/.env; \
		echo "✓ Created backend/.env file"; \
	else \
		echo "! backend/.env file already exists, skipping..."; \
	fi
	@echo ""
	@echo "Installing dependencies..."
	@$(MAKE) install
	@echo ""
	@echo "✓ Setup complete! Run 'make dev' to start the application."

install: ## Install frontend and backend dependencies
	@echo "Installing frontend dependencies..."
	@cd frontend && npm install
	@echo "✓ Frontend dependencies installed"
	@echo ""
	@echo "Installing backend dependencies (via Docker build)..."
	@echo "Dependencies will be installed when you run 'make dev'"
	@echo "✓ Ready to build"

##@ Development

dev: ## Start all services with Docker Compose (database, backend, frontend)
	@echo "Starting all services..."
	$(DOCKER_COMPOSE) up --build -d
	@echo ""
	@echo "✓ All services started!"
	@echo ""
	@echo "Services available at:"
	@echo "  - Frontend:  http://localhost:3000"
	@echo "  - Backend:   http://localhost:8000"
	@echo "  - Database:  localhost:5432"
	@echo ""
	@echo "Run 'make logs' to view logs"

stop: ## Stop all running Docker services
	@echo "Stopping all services..."
	$(DOCKER_COMPOSE) down
	@echo "✓ All services stopped"

clean: ## Clean up containers, volumes, and cache files
	@echo "Cleaning up Docker containers, volumes, and cache..."
	$(DOCKER_COMPOSE) down -v --remove-orphans
	@echo "Removing frontend build cache..."
	@rm -rf frontend/.next frontend/node_modules/.cache
	@echo "Removing backend cache..."
	@find backend -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find backend -type f -name "*.pyc" -delete 2>/dev/null || true
	@echo "✓ Cleanup complete"

##@ Database

migrate: ## Run database migrations using Alembic
	@echo "Running database migrations..."
	$(DOCKER_COMPOSE) exec $(BACKEND_SERVICE) alembic upgrade head
	@echo "✓ Migrations complete"

shell-db: ## Open a PostgreSQL shell in the database container
	@echo "Opening PostgreSQL shell..."
	$(DOCKER_COMPOSE) exec $(DB_SERVICE) psql -U recipe_user -d recipe_db

##@ Testing

test-backend: ## Run backend tests using pytest
	@echo "Running backend tests..."
	$(DOCKER_COMPOSE) exec $(BACKEND_SERVICE) pytest -v
	@echo "✓ Backend tests complete"

test-frontend: ## Run frontend tests using Jest
	@echo "Running frontend tests..."
	@cd frontend && npm test
	@echo "✓ Frontend tests complete"

##@ Code Quality

lint: ## Run linters for both frontend and backend
	@echo "Running frontend linter..."
	@cd frontend && npm run lint
	@echo "✓ Frontend linting complete"
	@echo ""
	@echo "Running backend linter (flake8, black, isort)..."
	$(DOCKER_COMPOSE) exec $(BACKEND_SERVICE) sh -c "flake8 . && black --check . && isort --check-only ."
	@echo "✓ Backend linting complete"

##@ Utilities

logs: ## View logs from all services (use Ctrl+C to exit)
	@echo "Viewing logs from all services..."
	$(DOCKER_COMPOSE) logs -f

shell-backend: ## Open a shell in the backend container
	@echo "Opening shell in backend container..."
	$(DOCKER_COMPOSE) exec $(BACKEND_SERVICE) /bin/sh

##@ Advanced

rebuild: ## Rebuild all Docker images from scratch (no cache)
	@echo "Rebuilding all images without cache..."
	$(DOCKER_COMPOSE) build --no-cache
	@echo "✓ Rebuild complete"

restart: ## Restart all services
	@echo "Restarting all services..."
	@$(MAKE) stop
	@$(MAKE) dev

ps: ## Show status of all containers
	@$(DOCKER_COMPOSE) ps
