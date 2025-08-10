#!/bin/bash

# CrawlerFleet Development Deployment Script

set -e

echo "🚀 Starting CrawlerFleet Development Environment..."

# Load environment variables
if [ -f .env.development ]; then
    echo "📋 Loading development environment variables..."
    export $(cat .env.development | xargs)
else
    echo "⚠️  Warning: .env.development file not found"
fi

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker and try again."
    exit 1
fi

# Stop any existing containers
echo "🛑 Stopping existing containers..."
docker compose --profile development down

# Pull latest images
echo "📦 Pulling latest Docker images..."
docker compose pull

# Build and start services
echo "🏗️  Building and starting services..."
docker compose --profile development up -d --build

# Wait for services to be healthy
echo "⏳ Waiting for services to be healthy..."
sleep 10

# Check service status
echo "📊 Service Status:"
docker compose ps

# Show service URLs
echo ""
echo "🌐 Service URLs:"
echo "  📱 API: http://localhost:8000"
echo "  📖 API Docs: http://localhost:8000/docs"
echo "  🗄️  pgAdmin: http://localhost:5050"
echo "    Username: admin@crawlerfleet.local"
echo "    Password: admin123"
echo "  🔴 Redis Commander: http://localhost:8081"
echo ""

# Test API health
echo "🏥 Testing API health..."
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ API is healthy!"
else
    echo "⚠️  API might still be starting up. Check logs with: docker compose logs api"
fi

echo "🎉 CrawlerFleet development environment is ready!"
echo "📋 Next steps:"
echo "  - View logs: docker compose logs -f"
echo "  - Stop services: docker compose --profile development down"
echo "  - View API docs: open http://localhost:8000/docs"
