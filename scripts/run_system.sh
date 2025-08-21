#!/bin/bash

# Define colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Project root directory
PROJECT_ROOT="$( cd "$( dirname "${BASH_SOURCE[0]}" )/.." && pwd )"

# Make sure we're in the project root
cd "$PROJECT_ROOT" || { echo -e "${RED}Cannot change to project directory${NC}"; exit 1; }

# Create logs directory
mkdir -p logs

# Kill existing processes
echo -e "${YELLOW}Stopping any existing servers...${NC}"
pkill -f "uvicorn backend.api.main:app" || true
pkill -f "python backend/main.py" || true
pkill -f "react-scripts start" || true

# Give processes time to terminate
sleep 5

# PORT
BACKEND_PORT=8000
FRONTEND_PORT=3000

check_port() {
  local port=$1
  if lsof -i :$port > /dev/null; then
    return 0 
  else
    return 1  
  fi
}

free_port() {
  local port=$1
  local pid=$(lsof -ti:$port)
  if [ -n "$pid" ]; then
    echo -e "${YELLOW}Force killing process $pid using port $port...${NC}"
    kill -9 $pid
    sleep 1
  fi
}

# If backend port is still in use, try to free it
if check_port $BACKEND_PORT; then
  echo -e "${YELLOW}Port $BACKEND_PORT is still in use. Trying to free it...${NC}"
  free_port $BACKEND_PORT
  
  # Check again
  if check_port $BACKEND_PORT; then
    echo -e "${RED}Port $BACKEND_PORT is still in use. Please free up this port and try again.${NC}"
    echo -e "${YELLOW}Try running: ./scripts/free_port.sh 8000${NC}"
    exit 1
  fi
fi

# If frontend port is in use, try to free it
if check_port $FRONTEND_PORT; then
  echo -e "${YELLOW}Port $FRONTEND_PORT is in use. Trying to free it...${NC}"
  free_port $FRONTEND_PORT
  
  # Check again
  if check_port $FRONTEND_PORT; then
    echo -e "${RED}Port $FRONTEND_PORT is still in use. Please free up this port and try again.${NC}"
    echo -e "${YELLOW}Try running: ./scripts/free_port.sh 3000${NC}"
    exit 1
  fi
fi

# Activate virtual environment if it exists
if [ -d "venv" ]; then
  echo -e "${GREEN}Activating virtual environment...${NC}"
  source venv/bin/activate
fi

# Start the backend server
echo -e "${YELLOW}Starting backend server...${NC}"
python backend/main.py > logs/backend.log 2>&1 &
BACKEND_PID=$!

# Check if backend started successfully
sleep 5
if ! ps -p $BACKEND_PID > /dev/null; then
  echo -e "${RED}Backend failed to start properly. Check logs/backend.log for errors.${NC}"
  cat logs/backend.log
  exit 1
fi
echo -e "${GREEN}Backend started with PID: $BACKEND_PID${NC}"

# Wait for backend to initialize fully
echo -e "${YELLOW}Waiting for backend to initialize (10 seconds)...${NC}"
sleep 10

# Start the frontend server with the chosen port
echo -e "${YELLOW}Starting frontend server...${NC}"
cd frontend || { echo -e "${RED}Frontend directory not found${NC}"; exit 1; }
PORT=$FRONTEND_PORT npm start > ../logs/frontend.log 2>&1 &
FRONTEND_PID=$!

# Wait for frontend to start
echo -e "${YELLOW}Waiting for frontend to start...${NC}"
sleep 10

# Check if frontend started successfully
if ! ps -p $FRONTEND_PID > /dev/null; then
  echo -e "${RED}Frontend failed to start properly. Check logs/frontend.log for errors.${NC}"
  cat ../logs/frontend.log
  echo -e "${RED}System startup failed due to frontend issues${NC}"
  echo -e "${YELLOW}Stopping backend server...${NC}"
  kill $BACKEND_PID
  exit 1
fi

echo -e "${GREEN}System started successfully!${NC}"
echo -e "${GREEN}Backend running on http://localhost:$BACKEND_PORT/api/v1${NC}"
echo -e "${GREEN}Frontend running on http://localhost:$FRONTEND_PORT${NC}"
echo -e "${GREEN}Use Ctrl+C to stop all servers when done${NC}"

# Keep script running to show output and make it easier to terminate servers
echo -e "${YELLOW}Press Ctrl+C to stop all servers${NC}"
wait