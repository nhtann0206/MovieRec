#!/usr/bin/env python3
"""
Script to refresh movie data in the database
"""
import os
import sys
import logging
import argparse
from pathlib import Path
import datetime

# Add project root to path
project_root = Path(__file__).resolve().parent.parent
sys.path.append(str(project_root))

from crawler.tmdb_crawler import crawl_movies
from crawler.data_processor import process_and_import_movies
from backend.database.connection import SessionLocal
from backend.database.models import Movie, Genre, Actor
from sqlalchemy import text, func

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

def clear_movies_table(db, clear_related=True):
    """
    Clear the movies table and optionally related tables
    
    Args:
        db: Database session
        clear_related: Whether to clear related tables (genres, actors)
        
    Returns:
        Number of movies deleted
    """
    try:
        # Count movies before deletion for reporting
        movie_count = db.query(func.count(Movie.movie_id)).scalar() or 0
        
        # Get database table information
        from sqlalchemy import inspect
        inspector = inspect(db.get_bind())
        existing_tables = inspector.get_table_names()
        
        logger.info(f"Found tables: {', '.join(existing_tables)}")
        
        # First, try to disable foreign key constraints temporarily
        logger.info("Temporarily disabling foreign key constraints...")
        try:
            # PostgreSQL-specific command to disable constraints
            db.execute(text("SET session_replication_role = 'replica';"))
        except Exception as e:
            logger.warning(f"Could not disable constraints (not critical): {e}")
        
        if clear_related:
            # Clear junction tables first (these have the foreign keys)
            # Check actual table names in the database
            junction_tables = [
                "movie_genre", "movie_actor",  # Check actual names in your schema
                "view_history", "movie_reviews", 
                "favorites", "watch_later", "shared_recommendations"
            ]
            
            for table in junction_tables:
                if table in existing_tables:
                    try:
                        result = db.execute(text(f"DELETE FROM {table}"))
                        logger.info(f"Cleared {result.rowcount} rows from {table}")
                    except Exception as e:
                        logger.warning(f"Error clearing {table}: {e}")
                else:
                    logger.info(f"Table {table} not found - skipping")
        
        # Now delete from the movies table
        if "movies" in existing_tables:
            try:
                logger.info("Clearing movies table...")
                # Use a direct SQL query with CASCADE option to handle remaining constraints
                result = db.execute(text("DELETE FROM movies CASCADE"))
                logger.info(f"Deleted {result.rowcount} movies")
            except Exception as e:
                logger.error(f"Error deleting from movies table: {e}")
                # Fallback - try to get table constraints
                logger.info("Attempting alternative deletion approach...")
                
                try:
                    # Get all foreign key constraints
                    fkeys_info = []
                    for table_name in existing_tables:
                        fkeys = inspector.get_foreign_keys(table_name)
                        for fkey in fkeys:
                            if fkey.get('referred_table') == 'movies':
                                fkeys_info.append({
                                    'table': table_name,
                                    'constraint': fkey.get('name')
                                })
                    
                    if fkeys_info:
                        logger.info(f"Found constraints: {fkeys_info}")
                        # Delete from each table with constraints
                        for fkey_info in fkeys_info:
                            try:
                                db.execute(text(f"DELETE FROM {fkey_info['table']}"))
                                logger.info(f"Cleared {fkey_info['table']} to remove constraints")
                            except Exception as inner_err:
                                logger.warning(f"Could not clear {fkey_info['table']}: {inner_err}")
                        
                        # Now try deleting movies again
                        result = db.execute(text("DELETE FROM movies"))
                        logger.info(f"Deleted {result.rowcount} movies on second attempt")
                except Exception as fallback_err:
                    logger.error(f"Fallback approach failed: {fallback_err}")
                    raise
        else:
            logger.warning("Movies table not found - nothing to delete")
        
        # Re-enable foreign key constraints
        try:
            db.execute(text("SET session_replication_role = 'origin';"))
        except Exception as e:
            logger.warning(f"Error re-enabling constraints (not critical): {e}")
        
        # Commit changes
        db.commit()
        
        return movie_count
        
    except Exception as e:
        logger.error(f"Error clearing movies table: {e}")
        # Try to rollback and restore constraints
        try:
            db.execute(text("SET session_replication_role = 'origin';"))
            db.rollback()
        except:
            pass
        return 0

def refresh_movie_data(count=100, reset=False, backup=True):
    """
    Refresh movie data in the database
    
    Args:
        count: Number of movies to crawl
        reset: Whether to reset the database before importing
        backup: Whether to backup the database before resetting
        
    Returns:
        Dictionary with results
    """
    try:
        start_time = datetime.datetime.now()
        
        # Create database session
        db = SessionLocal()
        
        try:
            # Backup database if requested
            if backup and reset:
                try:
                    from backend.database.utils import backup_database
                    backup_path = backup_database()
                    if backup_path:
                        logger.info(f"Database backed up to {backup_path}")
                    else:
                        logger.warning("Failed to create database backup")
                except Exception as e:
                    logger.warning(f"Error creating database backup: {e}")
            
            # Clear movies table if reset is requested
            if reset:
                deleted_count = clear_movies_table(db)
                logger.info(f"Cleared {deleted_count} movies from database")
            
            # Crawl new movies
            logger.info(f"Crawling {count} movies from TMDb...")
            movies = crawl_movies(count=count)
            logger.info(f"Crawled {len(movies)} movies")
            
            # Process and import movies
            logger.info("Processing and importing movies...")
            success = process_and_import_movies(movies)
            
            end_time = datetime.datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            logger.info(f"Movie data refresh completed in {duration:.2f} seconds")
            
            return {
                "status": "success" if success else "partial",
                "crawled_count": len(movies),
                "reset": reset,
                "duration_seconds": duration
            }
            
        finally:
            db.close()
            
    except Exception as e:
        logger.error(f"Error refreshing movie data: {e}")
        return {
            "status": "error",
            "error": str(e)
        }

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="Refresh movie data in the database")
    parser.add_argument("--count", type=int, default=100, help="Number of movies to crawl")
    parser.add_argument("--reset", action="store_true", help="Reset database before importing")
    parser.add_argument("--no-backup", action="store_true", help="Skip database backup")
    args = parser.parse_args()
    
    # If reset is requested, get confirmation
    if args.reset:
        confirm = input("This will delete ALL existing movies from the database. Are you sure? [y/N]: ")
        if confirm.lower() != 'y':
            logger.info("Reset cancelled")
            return 1
    
    # Refresh movie data
    result = refresh_movie_data(
        count=args.count,
        reset=args.reset,
        backup=not args.no_backup
    )
    
    if result["status"] == "success":
        logger.info("Movie data refresh completed successfully")
        return 0
    elif result["status"] == "partial":
        logger.warning("Movie data refresh completed with warnings")
        return 0
    else:
        logger.error(f"Movie data refresh failed: {result.get('error', 'Unknown error')}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
