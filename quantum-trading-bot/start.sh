#!/bin/bash

# Quantum Trading Bot - Startup Script
# Author: MiniMax Agent

echo "================================================"
echo "🔬 Quantum Trading Bot for NSE/BSE"
echo "================================================"
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if we're in the correct directory
if [ ! -d "backend" ] || [ ! -d "frontend" ]; then
    echo -e "${YELLOW}Warning: Please run this script from the quantum-trading-bot directory${NC}"
    exit 1
fi

# Start backend server
echo -e "${BLUE}Starting Backend Server...${NC}"
cd backend

# Check if main.py exists
if [ ! -f "main.py" ]; then
    echo -e "${YELLOW}Error: main.py not found in backend directory${NC}"
    exit 1
fi

# Start the FastAPI server
echo -e "${GREEN}✓ Backend server starting on http://localhost:8000${NC}"
python main.py &
BACKEND_PID=$!

# Wait a moment for server to start
sleep 3

# Check if backend started successfully
if kill -0 $BACKEND_PID 2>/dev/null; then
    echo -e "${GREEN}✓ Backend server is running (PID: $BACKEND_PID)${NC}"
else
    echo -e "${YELLOW}Error: Backend server failed to start${NC}"
    exit 1
fi

echo ""
echo -e "${BLUE}Starting Frontend...${NC}"
cd ../frontend

# Check if index.html exists
if [ ! -f "index.html" ]; then
    echo -e "${YELLOW}Error: index.html not found in frontend directory${NC}"
    kill $BACKEND_PID
    exit 1
fi

# Start simple HTTP server for frontend
echo -e "${GREEN}✓ Frontend server starting on http://localhost:8080${NC}"
python3 -m http.server 8080 &
FRONTEND_PID=$!

sleep 2

echo ""
echo "================================================"
echo -e "${GREEN}✓ Quantum Trading Bot is now running!${NC}"
echo "================================================"
echo ""
echo "📊 Dashboard: http://localhost:8080"
echo "🔌 API: http://localhost:8000"
echo "📖 API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop the servers"
echo ""

# Function to cleanup on exit
cleanup() {
    echo ""
    echo -e "${YELLOW}Shutting down servers...${NC}"
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    echo -e "${GREEN}✓ Servers stopped${NC}"
    exit 0
}

# Trap Ctrl+C
trap cleanup INT

# Wait for user interrupt
wait
