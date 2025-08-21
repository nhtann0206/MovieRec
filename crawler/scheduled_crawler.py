#!/usr/bin/env python
"""
Scheduled movie data crawler for regular data refresh
This script can be run manually or scheduled with a task scheduler like Airflow
"""
import os
import sys
import logging
import argparse
import json
import datetime
from pathlib import Path
from typing import Optional, Dict, List

# Add project root to path
project_root = Path(__file__).resolve().parent.parent
sys.path.append(str(project_root))

from crawler.tmdb_crawler import TMDbCrawler, crawl_movies
from crawler.youtube_crawler import find_trailers
from crawler.utils import ensure_directory, save_json
from backend.config.settings import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(project_root, "logs", "crawler.log")),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def get_data_directory() -> str:
    """Get the directory where data should be stored"""
    data_dir = os.path.join(project_root, "data")
    ensure_directory(data_dir)
    return data_dir

def get_run_timestamp() -> str:
    """Get a formatted timestamp for the current run"""
    return datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

def crawl_and_save_data(
    count: int = 100, 
    output_dir: Optional[str] = None
) -> Dict:
    """
    Crawl movie data and save it to files
    
    Args:
        count: Number of movies to crawl
        output_dir: Directory to save data (defaults to data/raw/YYYYMMDD_HHMMSS)
    
    Returns:
        Dictionary with paths to saved files
    """
    timestamp = get_run_timestamp()
    
    if output_dir is None:
        data_dir = get_data_directory()
        output_dir = os.path.join(data_dir, "raw", timestamp)
    
    ensure_directory(output_dir)
    logger.info(f"Will save crawled data to: {output_dir}")
    
    # Paths for saving data
    movies_file = os.path.join(output_dir, "movies.json")
    
    # Step 1: Crawl movie data (includes trailers directly from TMDb)
    logger.info(f"Crawling {count} movies from TMDb...")
    try:
        movies = crawl_movies(count=count)
        save_json(movies, movies_file)
        logger.info(f"Saved {len(movies)} movies to {movies_file}")
    except Exception as e:
        logger.error(f"Failed to crawl movies: {e}")
        return {"status": "error", "error": str(e)}
    
    logger.info("Crawling completed successfully")
    return {
        "status": "success",
        "timestamp": timestamp,
        "movies_file": movies_file,
        "movie_count": len(movies)
    }

def import_to_database(data_file: str) -> Dict:
    """
    Import crawled data to the database
    
    Args:
        data_file: Path to the JSON file with movie data
        
    Returns:
        Dictionary with import statistics
    """
    from crawler.data_processor import process_and_import_movies
    from backend.database.connection import SessionLocal
    
    logger.info(f"Importing data from {data_file} to database...")
    
    try:
        # Load data from file
        with open(data_file, 'r', encoding='utf-8') as f:
            movies = json.load(f)
        
        # Import to database
        success = process_and_import_movies(movies)
        
        if success:
            logger.info(f"Successfully imported {len(movies)} movies to database")
            return {"status": "success", "count": len(movies)}
        else:
            logger.error("Failed to import movies to database")
            return {"status": "error", "error": "Database import failed"}
            
    except Exception as e:
        logger.error(f"Error importing data to database: {e}")
        return {"status": "error", "error": str(e)}

def main():
    """Main entry point for the script"""
    # Parse command line arguments
    parser = argparse.ArgumentParser(description="Scheduled movie data crawler")
    parser.add_argument("--count", type=int, default=100, help="Number of movies to crawl")
    parser.add_argument("--import-db", action="store_true", help="Import data to database")
    parser.add_argument("--output-dir", type=str, help="Output directory for data")
    args = parser.parse_args()
    
    # Create logs directory if it doesn't exist
    logs_dir = os.path.join(project_root, "logs")
    ensure_directory(logs_dir)
    
    # Crawl and save data
    result = crawl_and_save_data(
        count=args.count,
        output_dir=args.output_dir
    )
    
    # Import to database if requested
    if args.import_db and result["status"] == "success":
        import_result = import_to_database(result["movies_file"])
        logger.info(f"Database import result: {import_result}")
    
    logger.info("Script execution completed")
    return 0

if __name__ == "__main__":
    sys.exit(main())
