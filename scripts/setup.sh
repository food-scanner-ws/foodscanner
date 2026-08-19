#!/bin/bash
set -e

echo "=== FoodScanner Setup ==="

# Check requirements
if ! command -v docker &> /dev/null; then
    echo "Error: docker is not installed."
    exit 1
fi

if ! docker compose version &> /dev/null; then
    echo "Error: docker compose plugin is not installed."
    exit 1
fi

DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )/.." && pwd )"
cd "$DIR"

# Setup .env
if [ ! -f .env ]; then
    echo "Creating .env from .env.example..."
    cp .env.example .env
    
    # Generate random secret
    SECRET=$(openssl rand -hex 32 2>/dev/null || date +%s | sha256sum | base64 | head -c 64)
    sed -i "s/SECRET_KEY=your-secret-key-change-this-in-production/SECRET_KEY=$SECRET/g" .env
    
    read -p "Enter your email for reports (or press enter to skip): " user_email
    if [ ! -z "$user_email" ]; then
        sed -i "s/REPORT_EMAIL=rithwikvallabhantv@gmail.com/REPORT_EMAIL=$user_email/g" .env
    fi
else
    echo ".env file already exists, skipping creation."
fi

# Create volumes manually to avoid permission issues
mkdir -p data uploads model_cache frontend backend inference

# Provide stubs for folders so build doesn't fail instantly if they are completely empty
# We just add a trivial Dockerfile if it doesn't exist
for service in frontend backend inference; do
    if [ ! -f "$service/Dockerfile" ]; then
        echo "FROM alpine:latest" > "$service/Dockerfile"
        echo "CMD [\"echo\", \"Mock $service running...\"]" >> "$service/Dockerfile"
    fi
done

echo "Building and starting containers..."
docker compose up -d --build

echo ""
echo "=== Setup Complete ==="
echo "Services are starting up. It may take a minute for them to become healthy."
echo "- Frontend: http://localhost:3000"
echo "- Backend API: http://localhost:8000"
echo "- Inference API: http://localhost:8001"
echo ""
echo "To view logs, run: docker compose logs -f"
