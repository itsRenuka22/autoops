#!/bin/bash

# AutoOps Run Script
# Starts both the telemetry service and backend

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo "========================================"
echo "        AutoOps Startup Script"
echo "========================================"

# Check if .env exists
if [ ! -f "$PROJECT_DIR/backend/.env" ]; then
    echo "Warning: .env file not found!"
    echo "Creating from .env.example..."
    cp "$PROJECT_DIR/backend/.env.example" "$PROJECT_DIR/backend/.env"
    echo "Please edit $PROJECT_DIR/backend/.env with your ANTHROPIC_API_KEY"
fi

# Create data directory
mkdir -p "$PROJECT_DIR/backend/data"

# Initialize database
echo ""
echo "Initializing database..."
cd "$PROJECT_DIR"
python -m scripts.setup_db

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "Shutting down..."
    kill $TELEMETRY_PID 2>/dev/null || true
    kill $BACKEND_PID 2>/dev/null || true
    exit 0
}

trap cleanup SIGINT SIGTERM

# Start telemetry service
echo ""
echo "Starting Telemetry Service on port 8001..."
cd "$PROJECT_DIR/telemetry_service"
python -m uvicorn server:app --host 0.0.0.0 --port 8001 &
TELEMETRY_PID=$!
sleep 2

# Start backend
echo ""
echo "Starting AutoOps Backend on port 8000..."
cd "$PROJECT_DIR/backend"
python -m uvicorn main:app --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
sleep 2

echo ""
echo "========================================"
echo "AutoOps is running!"
echo ""
echo "  Backend:   http://localhost:8000"
echo "  Telemetry: http://localhost:8001"
echo "  API Docs:  http://localhost:8000/docs"
echo ""
echo "To start a scenario:"
echo "  curl -X POST http://localhost:8001/scenarios/payment_timeout/start"
echo ""
echo "Press Ctrl+C to stop"
echo "========================================"

# Wait for processes
wait
