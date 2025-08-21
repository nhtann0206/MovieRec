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

if [ -z "$1" ]; then
  echo -e "${RED}Error: Please provide a username or user ID${NC}"
  echo -e "Usage: $0 <username or user_id> [--force]"
  exit 1
fi

USER="$1"
FORCE_FLAG=""

# Check for --force flag
if [ "$2" == "--force" ]; then
  FORCE_FLAG="--force"
fi

echo -e "${YELLOW}============================================${NC}"
echo -e "${YELLOW}Starting user history reset process${NC}"
echo -e "${YELLOW}This will reset ALL history for user: $USER${NC}"
echo -e "${YELLOW}============================================${NC}"

# Activate virtual environment if it exists
if [ -d "venv" ]; then
  echo -e "${GREEN}Activating virtual environment...${NC}"
  source venv/bin/activate
fi

# Run the Python script
python scripts/reset_user_history.py "$USER" $FORCE_FLAG

# Check if reset was successful
if [ $? -eq 0 ]; then
  echo -e "${GREEN}============================================${NC}"
  echo -e "${GREEN}User history reset completed successfully!${NC}"
  echo -e "${GREEN}============================================${NC}"
else
  echo -e "${RED}============================================${NC}"
  echo -e "${RED}User history reset failed!${NC}"
  echo -e "${RED}Check the logs for details${NC}"
  echo -e "${RED}============================================${NC}"
  exit 1
fi

echo -e "${YELLOW}Do you want to restart the system now? (y/n)${NC}"
read -r answer
if [[ $answer == "y" || $answer == "Y" ]]; then
  ./scripts/run_system.sh
fi
