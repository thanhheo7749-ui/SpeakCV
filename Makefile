.PHONY: all dev frontend backend install install-frontend install-backend test lint build docker-up docker-down

FRONTEND_DIR = src/frontend
BACKEND_DIR = src/backend

all: dev

dev:
	@echo "Starting frontend (port 3000) and backend (port 8000)..."
	@$(MAKE) -j2 frontend backend

frontend:
	cd $(FRONTEND_DIR) && npm run dev

backend:
	cd $(BACKEND_DIR) && python run_backend.py

install: install-frontend install-backend

install-frontend:
	cd $(FRONTEND_DIR) && npm ci

install-backend:
	cd $(BACKEND_DIR) && pip install -r requirements.txt

test:
	cd $(BACKEND_DIR) && python -m pytest -v

lint:
	cd $(FRONTEND_DIR) && npm run lint

build:
	cd $(FRONTEND_DIR) && npm run build

docker-up:
	docker compose up -d --build

docker-down:
	docker compose down
