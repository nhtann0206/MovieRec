#!/usr/bin/env python3
"""
Script to completely reset the database, removing all movie-related content
"""
import os
import sys
import logging
from pathlib import Path
import argparse
from sqlalchemy import create_engine, text, MetaData, Table, inspect
from sqlalchemy.exc import SQLAlchemyError

# Add project root to path
project_root = Path(__file__).resolve().parent.parent
sys.path.append(str(project_root))

# Import settings directly
from backend.config.settings import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

def clear_all_tables(confirm=False, clear_user_data=False):
    """Completely clear all tables related to movies"""
    if not confirm:
        user_confirm = input("⚠️  WARNING: This will DELETE ALL DATA from the database! Type 'RESET ALL' to confirm: ")
        if user_confirm != "RESET ALL":
            logger.info("Operation cancelled")
            return False

    try:
        # Connect to database
        engine = create_engine(settings.DATABASE_URL)
        
        # Tables to clear in order (to avoid foreign key issues)
        tables_to_clear = [
            # Association tables first
            "movie_genre", "movie_actor",
            
            # User-movie relationship tables
            "view_history", "movie_reviews", "watch_later", 
            "favorites", "shared_recommendations",
            
            # Main content tables
            "movies", "genres", "actors",
        ]
        
        # Tables with user data that might need to be preserved
        user_data_tables = [
            "friends", "user_preferences"
        ]
        
        # Add user data tables if requested
        if clear_user_data:
            tables_to_clear.extend(user_data_tables)
        
        with engine.begin() as conn:
            # Disable foreign key checks temporarily for easier deletion
            conn.execute(text("SET CONSTRAINTS ALL DEFERRED"))
            
            # Delete data from each table
            for table in tables_to_clear:
                try:
                    logger.info(f"Clearing {table} table...")
                    result = conn.execute(text(f"DELETE FROM {table}"))
                    logger.info(f"Removed {result.rowcount} rows from {table}")
                except SQLAlchemyError as e:
                    logger.error(f"Error clearing table {table}: {e}")
            
            # Verify each table is empty
            for table in tables_to_clear:
                try:
                    count = conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
                    if count > 0:
                        logger.warning(f"Table {table} still has {count} rows after clearing!")
                    else:
                        logger.info(f"Verified: Table {table} is empty")
                except SQLAlchemyError as e:
                    logger.error(f"Error checking table {table}: {e}")
        
        # Reset user profile embeddings to force regeneration
        with engine.begin() as conn:
            try:
                logger.info("Resetting user profile embeddings...")
                conn.execute(text("UPDATE users SET profile_embedding = NULL"))
                logger.info("User profile embeddings reset")
            except SQLAlchemyError as e:
                logger.error(f"Error resetting user profile embeddings: {e}")
        
        # Reset sequences (auto-increment IDs)
        with engine.begin() as conn:
            # Get all sequences in the database
            sequences = conn.execute(text(
                "SELECT sequence_name FROM information_schema.sequences WHERE sequence_schema = 'public'"
            )).fetchall()
            
            # Reset each sequence
            for seq in sequences:
                seq_name = seq[0]
                try:
                    logger.info(f"Resetting sequence {seq_name}...")
                    conn.execute(text(f"ALTER SEQUENCE {seq_name} RESTART WITH 1"))
                except SQLAlchemyError as e:
                    logger.error(f"Error resetting sequence {seq_name}: {e}")
        
        logger.info("Database reset completed successfully!")
        return True
        
    except Exception as e:
        logger.error(f"Error during database reset: {e}")
        return False

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="Reset the database by removing all movie-related content")
    parser.add_argument("--force", action="store_true", help="Skip confirmation prompt")
    parser.add_argument("--clear-user-data", action="store_true", help="Also clear user preferences and relationships")
    args = parser.parse_args()
    
    logger.info("Starting database reset process...")
    
    success = clear_all_tables(confirm=args.force, clear_user_data=args.clear_user_data)
    if success:
        logger.info("✅ Database reset completed successfully")
        return 0
    else:
        logger.error("❌ Database reset failed or was cancelled")
        return 1

if __name__ == "__main__":
    sys.exit(main())
