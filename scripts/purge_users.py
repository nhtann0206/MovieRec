#!/usr/bin/env python3
"""
Script to delete all user accounts from the database (except admin users)
"""
import os
import sys
import logging
from pathlib import Path
import argparse
from sqlalchemy import create_engine, text, delete
from sqlalchemy.exc import SQLAlchemyError

# Add project root to path
project_root = Path(__file__).resolve().parent.parent
sys.path.append(str(project_root))

from backend.config.settings import settings
from backend.database.connection import SessionLocal
from backend.database.models import User, ViewHistory, MovieReview, Favorite, WatchLater, Friend, UserPreference, SharedRecommendation

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def purge_all_users(confirm=False, keep_admin=True):
    """
    Delete all users and their related data
    
    Args:
        confirm: Skip confirmation prompt if True
        keep_admin: Keep admin users if True
        
    Returns:
        Boolean indicating success
    """
    if not confirm:
        user_confirm = input("⚠️ WARNING: This will DELETE ALL USER ACCOUNTS and their data! Type 'PURGE ALL USERS' to confirm: ")
        if user_confirm != "PURGE ALL USERS":
            logger.info("Operation cancelled")
            return False
    
    try:
        db = SessionLocal()
        
        # Get user count before deletion
        total_users = db.query(User).count()
        logger.info(f"Found {total_users} users in the database")
        
        # First delete all user-related data
        tables_and_counts = [
            (ViewHistory, "view history entries"),
            (MovieReview, "movie reviews"),
            (Favorite, "favorites"),
            (WatchLater, "watch later entries"),
            (Friend, "friend connections"),
            (UserPreference, "user preferences"),
            (SharedRecommendation, "shared recommendations")
        ]
        
        for table, description in tables_and_counts:
            count = db.query(table).delete()
            logger.info(f"Deleted {count} {description}")
        
        # Then delete the users
        if keep_admin:
            # Check if User has an is_admin attribute
            has_is_admin = hasattr(User, 'is_admin')
            
            # Define admin usernames - can be customized based on your system
            admin_usernames = ['admin', 'administrator']
            
            if has_is_admin:
                # If is_admin attribute exists, use it
                admin_query = db.query(User).filter(User.is_admin == True)
                admin_count = admin_query.count()
            else:
                # Otherwise, check for admin by username
                admin_query = db.query(User).filter(User.username.in_(admin_usernames))
                admin_count = admin_query.count()
            
            if admin_count > 0:
                logger.info(f"Keeping {admin_count} admin users")
                
                if has_is_admin:
                    deleted = db.query(User).filter(User.is_admin != True).delete()
                else:
                    # Keep users with admin usernames
                    deleted = db.query(User).filter(~User.username.in_(admin_usernames)).delete()
            else:
                logger.warning("No admin users found. Creating a default admin...")
                # Create default admin
                admin = User(
                    username="admin",
                    email="admin@example.com"
                )
                
                # Set admin privileges if the field exists
                if has_is_admin:
                    setattr(admin, 'is_admin', True)
                
                # Set password - adjust method name if needed
                if hasattr(admin, 'set_password'):
                    admin.set_password("admin123")
                elif hasattr(admin, 'hash_password'):
                    admin.hash_password("admin123")
                else:
                    # Direct password setting if no hashing method available
                    admin.password = "admin123"  # Not secure, but temporary
                
                db.add(admin)
                
                # Delete all other users
                deleted = db.query(User).filter(User.username != "admin").delete()
        else:
            # Delete all users
            deleted = db.query(User).delete()
        
        logger.info(f"Deleted {deleted} user accounts")
        
        # Commit changes
        db.commit()
        
        # Reset sequences for user_id
        engine = create_engine(settings.DATABASE_URL)
        with engine.connect() as conn:
            conn.execute(text("ALTER SEQUENCE users_user_id_seq RESTART WITH 1"))
            conn.commit()
        
        logger.info("Successfully purged user accounts")
        return True
        
    except Exception as e:
        logger.error(f"Error purging user accounts: {e}")
        db.rollback()
        return False
    finally:
        db.close()

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="Delete all user accounts")
    parser.add_argument("--force", action="store_true", help="Skip confirmation prompt")
    parser.add_argument("--keep-admin", action="store_true", help="Keep admin users")
    args = parser.parse_args()
    
    logger.info("Starting user purge process...")
    success = purge_all_users(confirm=args.force, keep_admin=args.keep_admin)
    
    if success:
        logger.info("✅ User purge completed successfully")
        return 0
    else:
        logger.error("❌ User purge failed or was cancelled")
        return 1

if __name__ == "__main__":
    sys.exit(main())
