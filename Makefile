# BhimaVaani — Makefile
# Usage: make up | make down | make test | make logs

.PHONY: up down build logs restart test clean status

# Start all services (build if needed)
up:
	docker-compose up --build -d
	@echo ""
	@echo "BhimaVaani is starting..."
	@echo "Open: http://localhost"
	@echo "API:  http://localhost/api/docs"
	@echo "Health: http://localhost/api/v1/health"

# Start and show logs in foreground
up-logs:
	docker-compose up --build

# Stop all services
down:
	docker-compose down

# Stop and remove volumes (WARNING: deletes all data)
down-clean:
	docker-compose down -v

# Build images without starting
build:
	docker-compose build

# Show live logs
logs:
	docker-compose logs -f

# Show backend logs only
logs-backend:
	docker-compose logs -f backend

# Restart a service (make restart service=backend)
restart:
	docker-compose restart $(service)

# Check service status
status:
	docker-compose ps

# Run backend unit tests (no Docker required)
test-unit:
	cd backend && python tests/test_unit.py
	cd backend && python tests/test_claimready_standalone.py

# Run all backend tests (requires Docker running)
test-integration:
	docker-compose exec backend python -m pytest tests/ -v --tb=short

# Clean build artifacts
clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true

# Git commit with current status
commit:
	git add -A
	git commit -m "Phase 2: Working end-to-end prototype"
