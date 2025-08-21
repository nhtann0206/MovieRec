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

# Check if tabulate is installed
if ! python -c "import tabulate" &> /dev/null; then
  echo -e "${YELLOW}Installing required package 'tabulate'...${NC}"
  pip install tabulate
fi

# Process arguments
PATTERN=""
LIMIT="100"
FORMAT="table"

# Parse arguments
while [[ "$#" -gt 0 ]]; do
  case $1 in
    --pattern)
      PATTERN="$2"
      shift
      ;;
    --limit)
      LIMIT="$2"
      shift
      ;;
    --format)
      FORMAT="$2"
      shift
      ;;
    *)
      echo -e "${RED}Unknown parameter: $1${NC}"
      echo "Usage: $0 [--pattern PATTERN] [--limit NUMBER] [--format table|json|csv]"
      exit 1
      ;;
  esac
  shift
done

# Activate virtual environment if it exists
if [ -d "venv" ]; then
  echo -e "${GREEN}Activating virtual environment...${NC}"
  source venv/bin/activate
fi

# Build command with arguments
CMD="python scripts/list_users.py"

if [ -n "$PATTERN" ]; then
  CMD="$CMD --pattern \"$PATTERN\""
fi

CMD="$CMD --limit $LIMIT --format $FORMAT"

# Run the command
echo -e "${YELLOW}Listing users in the database...${NC}"
eval "$CMD"

exit $?
