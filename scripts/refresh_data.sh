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

echo -e "${YELLOW}===============================================${NC}"
echo -e "${YELLOW}      MOVIE DATABASE REFRESH UTILITY          ${NC}"
echo -e "${YELLOW}===============================================${NC}"

# Activate virtual environment if it exists
if [ -d "venv" ]; then
  echo -e "${GREEN}Activating virtual environment...${NC}"
  source venv/bin/activate
fi

# Check if database exists and has tables
echo -e "${YELLOW}Checking database...${NC}"
python -c "
from backend.database.connection import engine
from sqlalchemy import inspect
inspector = inspect(engine)
tables = inspector.get_table_names()
print(f'Found {len(tables)} tables in database')
for table in tables:
    print(f'- {table}')
"

# Parse command line arguments
MOVIE_COUNT=100
RESET=false
NO_BACKUP=false

while [[ $# -gt 0 ]]; do
  case $1 in
    --count|-c)
      MOVIE_COUNT="$2"
      shift 2
      ;;
    --reset|-r)
      RESET=true
      shift
      ;;
    --no-backup)
      NO_BACKUP=true
      shift
      ;;
    --help|-h)
      echo "Usage: $0 [options]"
      echo ""
      echo "Options:"
      echo "  --count, -c <number>   Number of movies to crawl (default: 100)"
      echo "  --reset, -r            Reset database before importing new movies"
      echo "  --no-backup            Skip database backup when resetting"
      echo "  --help, -h             Show this help message"
      echo ""
      exit 0
      ;;
    *)
      echo -e "${RED}Unknown option: $1${NC}"
      echo "Use --help for usage information"
      exit 1
      ;;
  esac
done

# Build command
CMD="python scripts/refresh_movie_data.py --count $MOVIE_COUNT"

if [ "$RESET" = true ]; then
  CMD="$CMD --reset"
  echo -e "${YELLOW}WARNING: This will delete ALL existing movies from the database${NC}"
fi

if [ "$NO_BACKUP" = true ]; then
  CMD="$CMD --no-backup"
fi

# Ask for confirmation if reset is enabled
if [ "$RESET" = true ]; then
  read -p "Are you sure you want to continue? [y/N] " CONFIRM
  if [[ "$CONFIRM" != "y" && "$CONFIRM" != "Y" ]]; then
    echo -e "${YELLOW}Operation cancelled${NC}"
    exit 0
  fi
fi

# Execute command
echo -e "${GREEN}Starting movie data refresh...${NC}"
echo "Command: $CMD"
eval "$CMD"

# Check result
if [ $? -eq 0 ]; then
  echo -e "${GREEN}Movie data refresh completed successfully${NC}"
  
  # Prompt to restart the system
  echo -e "${YELLOW}Do you want to restart the system to apply changes? [y/N]${NC}"
  read -p "" RESTART
  if [[ "$RESTART" == "y" || "$RESTART" == "Y" ]]; then
    echo -e "${GREEN}Restarting the system...${NC}"
    ./scripts/run_system.sh
  else
    echo -e "${YELLOW}Remember to restart the system to apply changes${NC}"
  fi
else
  echo -e "${RED}Movie data refresh failed${NC}"
  exit 1
fi
