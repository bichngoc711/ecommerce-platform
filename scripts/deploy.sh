 
#!/bin/bash

set -e

ENV=${1:-dev}
echo "Deploying to $ENV environment..."

# Load environment variables
if [ -f ".env.$ENV" ]; then
    export $(cat .env.$ENV | xargs)
fi

# Pull latest images
docker-compose -f docker-compose.yml -f docker-compose.$ENV.yml pull

# Start services
docker-compose -f docker-compose.yml -f docker-compose.$ENV.yml up -d --remove-orphans

# Wait for healthy
echo "Waiting for services to be healthy..."
sleep 30

# Run migrations
docker-compose exec product_service python manage.py migrate --noinput

# Clean up old images
docker image prune -f

echo "Deployment to $ENV complete!"