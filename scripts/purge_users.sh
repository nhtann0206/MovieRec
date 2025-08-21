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

# Process flags
FORCE_FLAG=""
KEEP_ADMIN_FLAG="--keep-admin"  # Default to keeping admin

# Check for --force flag
if [[ "$@" == *"--force"* ]]; then
  FORCE_FLAG="--force"
fi

# Check for --delete-all flag
if [[ "$@" == *"--delete-all"* ]]; then
  KEEP_ADMIN_FLAG=""
fi

echo -e "${RED}============================================${NC}"
echo -e "${RED}Starting user purge process${NC}"
echo -e "${RED}This will DELETE ALL USER ACCOUNTS!${NC}"
echo -e "${RED}============================================${NC}"

# Activate virtual environment if it exists
if [ -d "venv" ]; then
  echo -e "${GREEN}Activating virtual environment...${NC}"
  source venv/bin/activate
fi

# Run the Python script
python scripts/purge_users.py $FORCE_FLAG $KEEP_ADMIN_FLAG

# Check if purge was successful
if [ $? -eq 0 ]; then
  echo -e "${GREEN}============================================${NC}"
  echo -e "${GREEN}User purge completed successfully!${NC}"
  echo -e "${GREEN}============================================${NC}"
else
  echo -e "${RED}============================================${NC}"
  echo -e "${RED}User purge failed!${NC}"
  echo -e "${RED}Check the logs for details${NC}"
  echo -e "${RED}============================================${NC}"
  exit 1
fi

echo -e "${YELLOW}Do you want to restart the system now? (y/n)${NC}"
read -r answer
if [[ $answer == "y" || $answer == "Y" ]]; then
  ./scripts/run_system.sh
fi
