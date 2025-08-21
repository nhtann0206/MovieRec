#!/usr/bin/env python3
"""
Comprehensive system cleanup script
Removes all cached data, database content, and temporary files
"""
import os
import sys
import logging
import argparse
import shutil
from pathlib import Path
from datetime import datetime

# Add project root to path
project_root = Path(__file__).resolve().parent.parent
sys.path.append(str(project_root))

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def clear_database(backup=True, skip_confirmation=False):
    """
    Clear all database tables but keep the structure
    
    Args:
        backup: Whether to create a database backup before clearing
        skip_confirmation: Skip confirmation prompt
    """
    try:
        from backend.database.connection import SessionLocal, engine
        from sqlalchemy import text, inspect
        
        # Get confirmation first unless skipped
        if not skip_confirmation:
            confirm = input("This will delete ALL DATA from the database. Continue? [y/N]: ")
            if confirm.lower() != 'y':
                logger.info("Database clearing aborted")
                return
        
        # Create backup if requested
        if backup:
            from backend.database.utils import backup_database
            backup_path = backup_database()
            if backup_path:
                logger.info(f"Database backed up to {backup_path}")
            else:
                logger.warning("Failed to create database backup")
                confirm = input("Proceed without backup? [y/N]: ")
                if confirm.lower() != 'y':
                    return
        
        # Get session
        db = SessionLocal()
        
        try:
            # Get all table names
            inspector = inspect(engine)
            tables = inspector.get_table_names()
            
            # Skip certain tables if needed (e.g., alembic_version)
            skip_tables = ['alembic_version']
            tables = [t for t in tables if t not in skip_tables]
            
            # Drop all foreign key constraints first
            logger.info("Disabling foreign key constraints...")
            db.execute(text("SET FOREIGN_KEY_CHECKS = 0;"))
            
            # Truncate all tables
            for table in tables:
                logger.info(f"Clearing table: {table}")
                db.execute(text(f"TRUNCATE TABLE {table} CASCADE;"))
            
            # Re-enable foreign key constraints
            db.execute(text("SET FOREIGN_KEY_CHECKS = 1;"))
            
            # Commit changes
            db.commit()
            logger.info("Database cleared successfully")
            
        except Exception as e:
            logger.error(f"Error clearing database: {e}")
            db.rollback()
        finally:
            db.close()
            
    except ImportError as e:
        logger.error(f"Could not import database modules: {e}")
    except Exception as e:
        logger.error(f"Error accessing database: {e}")

def clear_vector_store():
    """Clear vector embeddings from database"""
    try:
        from backend.database.connection import SessionLocal
        from sqlalchemy import text
        
        db = SessionLocal()
        try:
            logger.info("Clearing vector embeddings from database...")
            db.execute(text("UPDATE movies SET description_embedding = NULL;"))
            db.execute(text("UPDATE users SET profile_embedding = NULL;"))
            db.commit()
            logger.info("Vector embeddings cleared")
        except Exception as e:
            logger.error(f"Error clearing vector embeddings: {e}")
            db.rollback()
        finally:
            db.close()
    except ImportError as e:
        logger.error(f"Could not import database modules: {e}")
    except Exception as e:
        logger.error(f"Error accessing database: {e}")

def clear_data_directory():
    """Clear data directory (crawled movies, etc.)"""
    data_dir = project_root / 'data'
    
    if not data_dir.exists():
        logger.warning(f"Data directory {data_dir} does not exist")
        return
    
    # Create backup of data directory
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = project_root / 'backups' / f"data_{timestamp}"
    
    try:
        logger.info(f"Creating backup of data directory to {backup_dir}")
        shutil.copytree(data_dir, backup_dir)
    except Exception as e:
        logger.warning(f"Failed to create data backup: {e}")
    
    # Clear data directory
    try:
        logger.info("Clearing data directory...")
        
        # Remove specific subdirectories but keep the structure
        for subdir in ['raw', 'processed', 'exports']:
            dir_path = data_dir / subdir
            if dir_path.exists():
                for item in dir_path.iterdir():
                    if item.is_dir():
                        shutil.rmtree(item)
                    else:
                        item.unlink()
                logger.info(f"Cleared {subdir} directory")
    except Exception as e:
        logger.error(f"Error clearing data directory: {e}")

def clear_cache_directory():
    """Clear cache directory"""
    cache_dir = project_root / 'cache'
    
    if not cache_dir.exists():
        # Try alternate locations
        cache_dir = project_root / '.cache'
        if not cache_dir.exists():
            logger.warning("Cache directory not found")
            return
    
    try:
        logger.info("Clearing cache directory...")
        
        # Remove all files and subdirectories in cache
        for item in cache_dir.iterdir():
            if item.is_dir():
                shutil.rmtree(item)
            else:
                item.unlink()
        
        logger.info("Cache directory cleared")
    except Exception as e:
        logger.error(f"Error clearing cache directory: {e}")

def clear_logs_directory():
    """Clear logs directory but keep the directory itself"""
    logs_dir = project_root / 'logs'
    
    if not logs_dir.exists():
        logger.warning("Logs directory not found")
        return
    
    try:
        logger.info("Clearing logs directory...")
        
        # Remove all files in logs directory
        for item in logs_dir.iterdir():
            if item.is_file():
                item.unlink()
        
        logger.info("Logs directory cleared")
    except Exception as e:
        logger.error(f"Error clearing logs directory: {e}")

def clear_temp_directories():
    """Clear temporary directories"""
    temp_dirs = [
        project_root / 'tmp',
        project_root / 'temp',
        project_root / '.temp',
        project_root / '__pycache__'
    ]
    
    for temp_dir in temp_dirs:
        if temp_dir.exists():
            try:
                logger.info(f"Clearing temporary directory: {temp_dir}")
                shutil.rmtree(temp_dir)
                logger.info(f"Removed {temp_dir}")
            except Exception as e:
                logger.error(f"Error clearing {temp_dir}: {e}")

def clear_redis_cache():
    """Clear Redis cache if Redis is being used"""
    try:
        import redis
        
        try:
            logger.info("Attempting to clear Redis cache...")
            r = redis.Redis(host='localhost', port=6379, db=0)
            r.flushall()
            logger.info("Redis cache cleared")
        except Exception as e:
            logger.error(f"Error clearing Redis cache: {e}")
    except ImportError:
        logger.info("Redis module not installed, skipping Redis cache clearing")

def clear_embedding_cache():
    """Clear embedding model cache"""
    try:
        from backend.embeddings.embedder import clear_cache
        logger.info("Clearing embedding model cache...")
        clear_cache()
        logger.info("Embedding cache cleared")
    except ImportError:
        logger.warning("Could not import embedder module, skipping embedding cache clearing")
    except Exception as e:
        logger.error(f"Error clearing embedding cache: {e}")

def main():
    parser = argparse.ArgumentParser(description="Clear all system data and caches")
    parser.add_argument("--no-backup", action="store_true", help="Skip database backup")
    parser.add_argument("--force", "-f", action="store_true", help="Skip confirmation prompts")
    parser.add_argument("--skip-db", action="store_true", help="Skip database clearing")
    parser.add_argument("--skip-data", action="store_true", help="Skip data directory clearing")
    parser.add_argument("--skip-cache", action="store_true", help="Skip cache clearing")
    parser.add_argument("--skip-logs", action="store_true", help="Skip logs clearing")
    parser.add_argument("--skip-vectors", action="store_true", help="Skip vector store clearing")
    
    args = parser.parse_args()
    
    # Get confirmation if not forced
    if not args.force:
        confirm = input("This will clear ALL DATA from the system including database content, cached data, etc. Continue? [y/N]: ")
        if confirm.lower() != 'y':
            logger.info("Operation cancelled")
            return
    
    # Clear everything
    if not args.skip_db:
        clear_database(backup=not args.no_backup, skip_confirmation=args.force)
        
    if not args.skip_vectors:
        clear_vector_store()
        
    if not args.skip_data:
        clear_data_directory()
        
    if not args.skip_cache:
        clear_cache_directory()
        clear_embedding_cache()
        clear_redis_cache()
        
    if not args.skip_logs:
        clear_logs_directory()
    
    clear_temp_directories()
    
    logger.info("System cleanup complete")
    
    # Remind about frontend cache
    print("\n===========================")
    print("IMPORTANT: Don't forget to clear your frontend cache too!")
    print("1. In the frontend, use the 'Refresh Data' button")
    print("2. Or press Ctrl+Shift+R in your browser")
    print("===========================\n")

if __name__ == "__main__":
    main()
