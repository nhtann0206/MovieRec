#!/bin/bash

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Project root directory
PROJECT_ROOT="$( cd "$( dirname "${BASH_SOURCE[0]}" )/.." && pwd )"

# Change to project root
cd "$PROJECT_ROOT" || { echo -e "${RED}Cannot change to project directory${NC}"; exit 1; }

# Activate virtual environment if it exists
if [ -d "venv" ]; then
  source venv/bin/activate
fi

# Make sure tabulate is installed
pip install tabulate &> /dev/null

# Define common presets
function show_help {
  echo -e "${YELLOW}Movie Database Management Tool${NC}"
  echo ""
  echo "Usage:"
  echo "  $0 [command] [options]"
  echo ""
  echo "Commands:"
  echo "  list              List all movies (default)"
  echo "  stats             Show database statistics"
  echo "  find [term]       Search movies by title"
  echo "  genre [name]      List movies by genre"
  echo "  detail [id]       Show details for a specific movie ID"
  echo "  export [format]   Export movie list (csv or json)"
  echo ""
  echo "Examples:"
  echo "  $0 list --limit 20                List 20 movies"
  echo "  $0 find \"Matrix\"                  Search for movies with 'Matrix' in title"
  echo "  $0 genre Action                   List Action movies"
  echo "  $0 stats                          Show database statistics" 
  echo "  $0 export csv --output movies.csv Export all movies to CSV"
  echo "  $0 detail 123                     Show details for movie ID 123"
  echo ""
}

# Parse command
CMD=${1:-list}
shift || true

case $CMD in
  list)
    python scripts/list_movies.py "$@"
    ;;
    
  stats)
    python scripts/list_movies.py --stats "$@"
    ;;
    
  find)
    if [ -z "$1" ]; then
      echo -e "${RED}Error: Missing search term${NC}"
      echo "Usage: $0 find \"search term\""
      exit 1
    fi
    TERM="$1"
    shift || true
    python scripts/list_movies.py --title "$TERM" --order-by "title" "$@"
    ;;
    
  genre)
    if [ -z "$1" ]; then
      echo -e "${RED}Error: Missing genre name${NC}"
      echo "Usage: $0 genre \"genre name\""
      exit 1
    fi
    GENRE="$1"
    shift || true
    python scripts/list_movies.py --genre "$GENRE" --order-by "rating" --desc "$@"
    ;;
    
  detail)
    if [ -z "$1" ]; then
      echo -e "${RED}Error: Missing movie ID${NC}"
      echo "Usage: $0 detail [movie_id]"
      exit 1
    fi
    ID="$1"
    shift || true
    python scripts/list_movies.py --id "$ID" "$@"
    ;;
    
  export)
    if [ -z "$1" ]; then
      echo -e "${RED}Error: Missing export format (csv or json)${NC}"
      echo "Usage: $0 export [csv|json] --output [filename]"
      exit 1
    fi
    FORMAT="$1"
    shift || true
    
    # Check if output is specified
    OUTPUT=""
    for ((i=1; i<=$#; i++)); do
      if [ "${!i}" = "--output" ]; then
        j=$((i+1))
        if [ $j -le $# ]; then
          OUTPUT="${!j}"
        fi
        break
      fi
    done
    
    # If no output specified, use default
    if [ -z "$OUTPUT" ]; then
      TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
      OUTPUT="data/exports/movies_${TIMESTAMP}.${FORMAT}"
      echo -e "${YELLOW}No output file specified, using: ${OUTPUT}${NC}"
      # Create directory if it doesn't exist
      mkdir -p "$(dirname "$OUTPUT")"
    fi
    
    python scripts/list_movies.py --export "$FORMAT" --output "$OUTPUT" "$@"
    
    # Check if export was successful
    if [ -f "$OUTPUT" ]; then
      echo -e "${GREEN}Successfully exported to: ${OUTPUT}${NC}"
    else
      echo -e "${RED}Export failed${NC}"
    fi
    ;;
    
  help)
    show_help
    ;;
    
  *)
    if [[ "$CMD" == "-h" || "$CMD" == "--help" ]]; then
      show_help
    else
      echo -e "${RED}Unknown command: ${CMD}${NC}"
      echo "Use '$0 help' to see available commands"
      exit 1
    fi
    ;;
esac
