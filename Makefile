.PHONY: install setup dev clean build

# --- Project Configuration ---
DB_NAME=recipe_db
DB_USER=recipe_user
DB_PASSWORD=secret_password
PROJECT_NAME=recipe-manager

# --- Targets ---

setup:
	@echo "Creating .env file..."
	@echo "DB_NAME=${DB_NAME}" > .env
	@echo "DB_USER=${DB_USER}" >> .env
	@echo "DB_PASSWORD=${DB_PASSWORD}" >> .env
	@echo "Backend URL for Frontend (important for Next.js API calls)"
	@echo "NEXT_PUBLIC_BACKEND_URL=http://localhost:8000" >> .env
	@echo "Setup complete: .env created."

install:
	@echo "Checking runtime versions..."
	@python3 --version
	@node --version

	@echo "Creating Python virtual environment..."
	# Create venv if it doesn't exist
	@/usr/bin/env python3 -m venv .venv

	@echo "Installing backend dependencies..."
	# Use the virtual environment's pip to install
	@./.venv/bin/pip install -r backend/requirements.txt

	@echo "Installing frontend dependencies..."
	@npm --prefix frontend install

	@echo "Dependencies installed!"

build:
	@echo "Building Docker images..."
	docker compose build --no-cache

dev: build
	@echo "Starting all services with Docker Compose..."
	docker compose up -d

clean:
	@echo "Stopping and removing containers..."
	docker compose down -v
	@echo "Removing Python virtual environment..."
	@rm -rf .venv
	@echo "Removing Node modules..."
	@rm -rf frontend/node_modules
	@echo "Cleaning up build context..."
	@docker builder prune -f
	@echo "Cleanup complete."

