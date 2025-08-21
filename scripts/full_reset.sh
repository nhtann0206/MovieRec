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

echo -e "${YELLOW}============================================${NC}"
echo -e "${YELLOW}Starting complete system reset process${NC}"
echo -e "${YELLOW}============================================${NC}"

# 1. Stop all running services
echo -e "${YELLOW}Stopping all services...${NC}"
pkill -f "python backend/main.py" || true
pkill -f "uvicorn backend.api.main:app" || true
pkill -f "react-scripts start" || true

# 2. Clear browser cache warning
echo -e "${YELLOW}Please manually clear your browser cache or use incognito mode${NC}"
echo -e "${YELLOW}after the reset is complete to see the changes.${NC}"

# 3. Reset database completely
echo -e "${RED}WARNING: About to completely reset the database!${NC}"
echo -e "${RED}This will remove ALL movies, users, reviews, etc.${NC}"
read -p "Are you sure you want to continue? (y/N): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${YELLOW}Operation cancelled${NC}"
    exit 0
fi

# Run the Python script to reset database
echo -e "${YELLOW}Resetting database...${NC}"
python scripts/reset_database.py --force

# 4. Crawl fresh movie data
echo -e "${YELLOW}Crawling fresh movie data...${NC}"
MOVIE_COUNT=100
if [ "$1" != "" ]; then
    MOVIE_COUNT=$1
fi

# Explicitly add the --force flag when calling refresh_data.sh
./scripts/refresh_data.sh "$MOVIE_COUNT" --force

# 5. Restart the backend
echo -e "${YELLOW}Starting backend service...${NC}"
cd "$PROJECT_ROOT" || exit
python backend/main.py > logs/backend.log 2>&1 &
BACKEND_PID=$!

# Wait for backend to initialize
echo -e "${YELLOW}Waiting for backend to initialize (10 seconds)...${NC}"
sleep 10

# Check if backend started successfully
if ! ps -p $BACKEND_PID > /dev/null; then
    echo -e "${RED}Backend failed to start properly.${NC}"
    echo -e "${RED}Check logs/backend.log for errors${NC}"
    cat logs/backend.log
    exit 1
fi

# 6. Clear frontend cache and restart
echo -e "${YELLOW}Clearing frontend cache...${NC}"
cd "$PROJECT_ROOT/frontend" || { echo -e "${RED}Frontend directory not found${NC}"; exit 1; }
rm -rf node_modules/.cache
rm -rf build

# Clear local storage in the browser (needs to be done manually)
echo -e "${YELLOW}NOTE: You may need to clear browser storage manually${NC}"
echo -e "${YELLOW}In Chrome DevTools: Application > Clear storage > Clear site data${NC}"

# 7. Start the frontend
echo -e "${GREEN}Starting frontend service...${NC}"
PORT=3000 npm start > ../logs/frontend.log 2>&1 &
FRONTEND_PID=$!

# Wait for frontend to start
echo -e "${YELLOW}Waiting for frontend to start (15 seconds)...${NC}"
sleep 15

# Check if frontend started successfully
if ! ps -p $FRONTEND_PID > /dev/null; then
    echo -e "${RED}Frontend failed to start properly.${NC}"
    echo -e "${RED}Check logs/frontend.log for errors${NC}"
    cat ../logs/frontend.log
    exit 1
fi

echo -e "${GREEN}============================================${NC}"
echo -e "${GREEN}System reset completed!${NC}"
echo -e "${GREEN}Backend running on http://localhost:8000/api/v1${NC}"
echo -e "${GREEN}Frontend running on http://localhost:3000${NC}"
echo -e "${GREEN}============================================${NC}"
echo -e "${YELLOW}IMPORTANT: Please open http://localhost:3000 in a new private/incognito browser window${NC}"
echo -e "${YELLOW}or clear your browser cache to see the new content.${NC}"
