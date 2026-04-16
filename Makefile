 
.PHONY: help build up down logs clean setup test

help:
	@echo "Available commands:"
	@echo "  make setup   - Initial setup"
	@echo "  make build   - Build all Docker images"
	@echo "  make up      - Start all services"
	@echo "  make down    - Stop all services"
	@echo "  make logs    - View logs"
	@echo "  make status  - Check service status"
	@echo "  make test    - Run tests"
	@echo "  make clean   - Clean up everything"

setup:
	@chmod +x scripts/*.sh
	@./scripts/setup_dev.sh

build:
	docker-compose build

up:
	docker-compose up -d

down:
	docker-compose down

logs:
	docker-compose logs -f

status:
	docker-compose ps
	@echo ""
	@echo "Health checks:"
	@curl -s http://localhost/health || echo "API Gateway: DOWN"
	@curl -s http://localhost:8001/health || echo "Auth Service: DOWN"
	@curl -s http://localhost:8003/health/ || echo "Product Service: DOWN"
	@curl -s http://localhost:5000/health || echo "AI Service: DOWN"

test:
	cd tests && pytest -v

clean:
	docker-compose down -v
	rm -rf */migrations/00*.py 2>/dev/null || true
	docker system prune -f

restart:
	docker-compose restart

migrate:
	docker-compose exec product_service python manage.py migrate
	docker-compose exec auth_service python -c "from infrastructure.database import init_db; init_db()"

seed:
	docker-compose exec product_service python seeds/categories_seed.py
	docker-compose exec product_service python seeds/brands_seed.py
	docker-compose exec product_service python seeds/products_seed.py

shell-product:
	docker-compose exec product_service python manage.py shell

shell-auth:
	docker-compose exec auth_service python