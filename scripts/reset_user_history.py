#!/usr/bin/env python3
"""
Script to reset a user's viewing history and force regeneration of recommendations
"""
import os
import sys
import logging
from pathlib import Path
import argparse
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError

# Add project root to path
project_root = Path(__file__).resolve().parent.parent
sys.path.append(str(project_root))

# Import settings
from backend.config.settings import settings
from backend.database.connection import SessionLocal
from backend.database.models import User, ViewHistory, MovieReview, Favorite, WatchLater

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

def reset_user_history(username_or_id, confirm=False):
    """
    Reset a user's viewing history and recommendations
    
    Args:
        username_or_id: Username or user ID to reset
        confirm: Skip confirmation prompt if True
        
    Returns:
        Boolean indicating success
    """
    if not confirm:
        user_confirm = input(f"⚠️  WARNING: This will DELETE ALL history for user '{username_or_id}'! Type 'RESET' to confirm: ")
        if user_confirm != "RESET":
            logger.info("Operation cancelled")
            return False
    
    try:
        db = SessionLocal()
        
        # Find the user by username or ID
        user = None
        if isinstance(username_or_id, int) or username_or_id.isdigit():
            user_id = int(username_or_id)
            user = db.query(User).filter(User.user_id == user_id).first()
        else:
            user = db.query(User).filter(User.username == username_or_id).first()
        
        if not user:
            logger.error(f"User not found: {username_or_id}")
            return False
        
        user_id = user.user_id
        logger.info(f"Found user: {user.username} (ID: {user_id})")
        
        # Delete view history
        view_count = db.query(ViewHistory).filter(ViewHistory.user_id == user_id).delete()
        logger.info(f"Deleted {view_count} view history entries")
        
        # Delete recommendations (movie reviews)
        review_count = db.query(MovieReview).filter(MovieReview.user_id == user_id).delete()
        logger.info(f"Deleted {review_count} movie reviews")
        
        # Delete favorites
        favorite_count = db.query(Favorite).filter(Favorite.user_id == user_id).delete()
        logger.info(f"Deleted {favorite_count} favorite entries")
        
        # Delete watch later list
        watchlater_count = db.query(WatchLater).filter(WatchLater.user_id == user_id).delete()
        logger.info(f"Deleted {watchlater_count} watch later entries")
        
        # Reset user profile embedding
        user.profile_embedding = None
        logger.info("Reset user profile embedding")
        
        # Commit changes
        db.commit()
        logger.info(f"Successfully reset history for user {user.username}")
        return True
        
    except Exception as e:
        logger.error(f"Error resetting user history: {e}")
        return False
    finally:
        db.close()

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description="Reset a user's viewing history")
    parser.add_argument("user", help="Username or user ID to reset")
    parser.add_argument("--force", action="store_true", help="Skip confirmation prompt")
    args = parser.parse_args()
    
    logger.info("Starting user history reset process...")
    success = reset_user_history(args.user, confirm=args.force)
    
    if success:
        logger.info("✅ User history reset completed successfully")
        return 0
    else:
        logger.error("❌ User history reset failed or was cancelled")
        return 1

if __name__ == "__main__":
    sys.exit(main())
