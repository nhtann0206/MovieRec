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
echo -e "${YELLOW}Starting system refresh process${NC}"
echo -e "${YELLOW}============================================${NC}"

# Activate virtual environment if it exists
if [ -d "venv" ]; then
  echo -e "${GREEN}Activating virtual environment...${NC}"
  source venv/bin/activate
fi

# Stop any running processes
echo -e "${YELLOW}Stopping running processes...${NC}"
pkill -f "python.*backend/main.py" || true
pkill -f "npm start" || true
sleep 2

# Clear server-side caches
echo -e "${YELLOW}Clearing backend caches...${NC}"
# Clear Redis cache if used
if command -v redis-cli &> /dev/null; then
  redis-cli flushall
  echo -e "${GREEN}Redis cache cleared${NC}"
fi

# Restart the system
echo -e "${YELLOW}Restarting the system...${NC}"
./scripts/run_system.sh

echo -e "${GREEN}============================================${NC}"
echo -e "${GREEN}System refresh complete${NC}"
echo -e "${GREEN}============================================${NC}"
echo -e "${GREEN}Remember to clear browser cache (press Ctrl+Shift+R)${NC}"
echo -e "${GREEN}or use the 'Refresh Data' button in the app.${NC}"
