#!/bin/bash

# Enterprise Loan Management System - Quick Setup Script
# This script sets up the complete Loan Management System with Docker

set -e

echo "🏦 Enterprise Loan Management System - Quick Setup"
echo "=================================================="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    echo "Visit: https://docs.docker.com/get-docker/"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    echo "Visit: https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✅ Docker and Docker Compose are installed"

# Create necessary directories
echo ""
echo "📁 Creating necessary directories..."
mkdir -p backend/uploads/documents
mkdir -p backend/uploads/temp
mkdir -p backend/logs
mkdir -p frontend/build

# Copy environment files if they don't exist
echo ""
echo "⚙️ Setting up environment configuration..."

if [ ! -f backend/.env ]; then
    echo "Creating backend environment file..."
    cp backend/.env.example backend/.env
    echo "⚠️ Please update backend/.env with your configuration"
fi

if [ ! -f frontend/.env ]; then
    echo "Creating frontend environment file..."
    cp frontend/.env.example frontend/.env
    echo "⚠️ Please update frontend/.env with your configuration"
fi

# Generate a secure secret key if not provided
echo ""
echo "🔐 Setting up security configuration..."
SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))" 2>/dev/null || openssl rand -base64 32 2>/dev/null || echo "change-me-in-production")
sed -i.bak "s/your-super-secret-key-change-in-production-min-32-chars/$SECRET_KEY/g" backend/.env

echo "✅ Security configuration updated"

# Pull and build images
echo ""
echo "🐳 Building and pulling Docker images..."
if command -v docker compose &> /dev/null; then
    docker compose build --no-cache
else
    docker-compose build --no-cache
fi

# Start the services
echo ""
echo "🚀 Starting services..."
if command -v docker compose &> /dev/null; then
    docker compose up -d
else
    docker-compose up -d
fi

echo ""
echo "⏳ Waiting for services to start..."
sleep 30

# Check service health
echo ""
echo "🏥 Checking service health..."

# Check PostgreSQL
if docker exec $(docker ps -qf "name=postgres" 2>/dev/null) pg_isready -U postgres -d loan_management &> /dev/null; then
    echo "✅ PostgreSQL is healthy"
else
    echo "❌ PostgreSQL is not responding"
fi

# Check Backend API
if curl -f http://localhost:8000/health &> /dev/null; then
    echo "✅ Backend API is healthy"
else
    echo "❌ Backend API is not responding"
fi

# Check Frontend
if curl -f http://localhost:3000 &> /dev/null; then
    echo "✅ Frontend is healthy"
else
    echo "❌ Frontend is not responding"
fi

# Display success message
echo ""
echo "🎉 Setup Complete!"
echo "=================="
echo ""
echo "🌐 Access the application:"
echo "   Frontend (Landing Page): http://localhost:3000"
echo "   Backend API:            http://localhost:8000"
echo "   API Documentation:      http://localhost:8000/docs"
echo "   Database:               localhost:5432"
echo ""
echo "👥 Default Login Credentials:"
echo "   Admin:    admin@lms.com / password123"
echo "   Business: business@acmecorp.com / password123"
echo "   Individual: client@johndoe.com / password123"
echo ""
echo "📋 Next Steps:"
echo "   1. Update backend/.env with your email settings"
echo "   2. Update frontend/.env if needed"
echo "   3. Configure SSL certificates for production"
echo "   4. Set up monitoring and backup solutions"
echo ""
echo "🔧 Management Commands:"
echo "   View logs:      docker-compose logs -f"
echo "   Stop services:  docker-compose down"
echo "   Restart:        docker-compose restart"
echo "   Reset data:     docker-compose down -v && docker-compose up -d"
echo ""
echo "📚 Documentation:"
echo "   API Docs: http://localhost:8000/docs"
echo "   GitHub: Check the repository README for detailed documentation"
echo ""
echo "💡 Need Help? Check the troubleshooting section in README.md"