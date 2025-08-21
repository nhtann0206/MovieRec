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

# Banner
echo -e "${YELLOW}===============================================${NC}"
echo -e "${YELLOW}      COMPLETE SYSTEM CLEANUP UTILITY         ${NC}"
echo -e "${YELLOW}===============================================${NC}"
echo -e "This utility will clear ALL system data including:"
echo -e "- Database content"
echo -e "- Vector embeddings"
echo -e "- Crawled movie data"
echo -e "- Cache files"
echo -e "- Logs"
echo -e ""

# Activate virtual environment if it exists
if [ -d "venv" ]; then
  echo -e "${GREEN}Activating virtual environment...${NC}"
  source venv/bin/activate
fi

# Get command line arguments
FORCE=false
NO_BACKUP=false
SKIP_DB=false
SKIP_DATA=false
SKIP_CACHE=false
SKIP_LOGS=false

# Parse command line arguments
while [[ $# -gt 0 ]]; do
  case "$1" in
    --force|-f)
      FORCE=true
      shift
      ;;
    --no-backup)
      NO_BACKUP=true
      shift
      ;;
    --skip-db)
      SKIP_DB=true
      shift
      ;;
    --skip-data)
      SKIP_DATA=true
      shift
      ;;
    --skip-cache)
      SKIP_CACHE=true
      shift
      ;;
    --skip-logs)
      SKIP_LOGS=true
      shift
      ;;
    *)
      echo -e "${RED}Unknown option: $1${NC}"
      echo "Usage: $0 [--force|-f] [--no-backup] [--skip-db] [--skip-data] [--skip-cache] [--skip-logs]"
      exit 1
      ;;
  esac
done

# Get confirmation if not forced
if [ "$FORCE" = false ]; then
  echo -e "${RED}WARNING: This will delete ALL data from the system.${NC}"
  read -p "Are you sure you want to proceed? [y/N] " CONFIRM
  if [[ "$CONFIRM" != "y" && "$CONFIRM" != "Y" ]]; then
    echo -e "${YELLOW}Operation cancelled${NC}"
    exit 0
  fi
fi

# First stop all running services
echo -e "${YELLOW}Stopping all services...${NC}"
pkill -f "python.*backend/main.py" || true
pkill -f "npm start" || true
sleep 2

# Run the Python cleanup script
CMD="python scripts/clean_system.py"

if [ "$FORCE" = true ]; then
  CMD="$CMD --force"
fi

if [ "$NO_BACKUP" = true ]; then
  CMD="$CMD --no-backup"
fi

if [ "$SKIP_DB" = true ]; then
  CMD="$CMD --skip-db"
fi

if [ "$SKIP_DATA" = true ]; then
  CMD="$CMD --skip-data"
fi

if [ "$SKIP_CACHE" = true ]; then
  CMD="$CMD --skip-cache"
fi

if [ "$SKIP_LOGS" = true ]; then
  CMD="$CMD --skip-logs"
fi

echo -e "${GREEN}Running cleanup...${NC}"
eval "$CMD"

# Also clear Redis cache if it's running
if command -v redis-cli &> /dev/null; then
  echo -e "${YELLOW}Flushing Redis cache...${NC}"
  redis-cli flushall || true
fi

# Also clear frontend node_modules if requested
if [ "$FORCE" = true ] && [ -d "frontend/node_modules" ]; then
  echo -e "${YELLOW}Clearing frontend node_modules...${NC}"
  rm -rf frontend/node_modules
  echo -e "${YELLOW}Remember to run 'npm install' in the frontend directory${NC}"
fi

echo -e "${GREEN}===============================================${NC}"
echo -e "${GREEN}      System cleanup completed                ${NC}"
echo -e "${GREEN}===============================================${NC}"
echo -e "${YELLOW}Next steps:${NC}"
echo -e "1. Restart the system with: ./scripts/run_system.sh"
echo -e "2. Clear your browser cache (press Ctrl+Shift+R)"
echo -e "3. Re-crawl movie data if needed: ./scripts/refresh_data.sh"
echo -e ""

echo -e "${YELLOW}Do you want to restart the system now? [y/N]${NC}"
read -p "" RESTART
if [[ "$RESTART" == "y" || "$RESTART" == "Y" ]]; then
  echo -e "${GREEN}Restarting the system...${NC}"
  ./scripts/run_system.sh
fi
