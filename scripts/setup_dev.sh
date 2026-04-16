 
#!/bin/bash

echo "========================================="
echo "E-commerce Microservices - Setup Script"
echo "========================================="

# Create network
echo "Creating Docker network..."
docker network create ecommerce_network 2>/dev/null || echo "Network already exists"

# Create .env file if not exists
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env
fi

# Build all services
echo "Building services..."
docker-compose build

# Start infrastructure first
echo "Starting infrastructure services..."
docker-compose up -d cache_layer message_queue search_engine graph_database

# Wait for databases
echo "Waiting for databases to be ready..."
sleep 10

# Run database migrations
echo "Running migrations..."
docker-compose run --rm product_service python manage.py migrate
docker-compose run --rm auth_service python -c "from infrastructure.database import init_db; init_db()"
docker-compose run --rm user_service python -c "from infrastructure.database import init_db; init_db()"
docker-compose run --rm cart_service python -c "from infrastructure.database import init_db; init_db()"
docker-compose run --rm order_service python -c "from infrastructure.database import init_db; init_db()"
docker-compose run --rm payment_service python -c "from infrastructure.database import init_db; init_db()"
docker-compose run --rm inventory_service python -c "from infrastructure.database import init_db; init_db()"

# Seed data
echo "Seeding product data..."
docker-compose run --rm product_service python seeds/categories_seed.py
docker-compose run --rm product_service python seeds/brands_seed.py
docker-compose run --rm product_service python seeds/products_seed.py

# Start all services
echo "Starting all services..."
docker-compose up -d

# Start monitoring and logging
echo "Starting monitoring and logging..."
docker-compose -f monitoring/docker-compose.yml up -d
docker-compose -f logging/docker-compose.yml up -d

echo "========================================="
echo "Setup complete!"
echo "========================================="
echo ""
echo "Services:"
echo "  API Gateway:        http://localhost"
echo "  Consul UI:          http://localhost:8500"
echo "  Grafana:            http://localhost:3000 (admin/admin123)"
echo "  Kibana:             http://localhost:5602"
echo "  Redis Commander:    http://localhost:8081"
echo "  RabbitMQ UI:        http://localhost:15672 (admin/admin123)"
echo ""
echo "Health checks:"
echo "  curl http://localhost/health"