from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from typing import List, Dict, Optional
import datetime
import logging

from . import models
from .models import WatchLater, Favorite, UserPreference, Friend, SharedRecommendation

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Watch Later functions
def add_to_watch_later(db: Session, user_id: int, movie_id: int) -> Optional[WatchLater]:
    """Add a movie to user's watch later list"""
    try:
        # Check if already exists
        existing = db.query(WatchLater).filter(
            WatchLater.user_id == user_id,
            WatchLater.movie_id == movie_id
        ).first()
        
        if existing:
            return existing
        
        # Create new entry
        watch_later = WatchLater(
            user_id=user_id,
            movie_id=movie_id
        )
        
        db.add(watch_later)
        db.commit()
        db.refresh(watch_later)
        return watch_later
        
    except Exception as e:
        logger.error(f"Error adding movie to watch later: {e}")
        db.rollback()
        return None

def remove_from_watch_later(db: Session, user_id: int, movie_id: int) -> bool:
    """Remove a movie from user's watch later list"""
    try:
        result = db.query(WatchLater).filter(
            WatchLater.user_id == user_id,
            WatchLater.movie_id == movie_id
        ).delete()
        
        db.commit()
        return result > 0
        
    except Exception as e:
        logger.error(f"Error removing from watch later: {e}")
        db.rollback()
        return False

def get_watch_later(db: Session, user_id: int, skip: int = 0, limit: int = 50) -> List[Dict]:
    """Get user's watch later list with movie details"""
    try:
        items = db.query(WatchLater).filter(
            WatchLater.user_id == user_id
        ).order_by(
            desc(WatchLater.added_at)
        ).offset(skip).limit(limit).all()
        
        # Get full movie details
        result = []
        for item in items:
            movie = db.query(models.Movie).filter(models.Movie.movie_id == item.movie_id).first()
            if movie:
                result.append({
                    "id": item.id,
                    "user_id": item.user_id,
                    "movie_id": item.movie_id,
                    "added_at": item.added_at,
                    "movie": movie
                })
        
        return result
        
    except Exception as e:
        logger.error(f"Error getting watch later: {e}")
        return []

# Favorites functions
def add_to_favorites(db: Session, user_id: int, movie_id: int) -> Optional[Favorite]:
    """Add a movie to user's favorites"""
    try:
        # Check if already exists
        existing = db.query(Favorite).filter(
            Favorite.user_id == user_id,
            Favorite.movie_id == movie_id
        ).first()
        
        if existing:
            return existing
        
        # Create new entry
        favorite = Favorite(
            user_id=user_id,
            movie_id=movie_id
        )
        
        db.add(favorite)
        db.commit()
        db.refresh(favorite)
        return favorite
        
    except Exception as e:
        logger.error(f"Error adding movie to favorites: {e}")
        db.rollback()
        return None

def remove_from_favorites(db: Session, user_id: int, movie_id: int) -> bool:
    """Remove a movie from user's favorites"""
    try:
        result = db.query(Favorite).filter(
            Favorite.user_id == user_id,
            Favorite.movie_id == movie_id
        ).delete()
        
        db.commit()
        return result > 0
        
    except Exception as e:
        logger.error(f"Error removing from favorites: {e}")
        db.rollback()
        return False

def get_favorites(db: Session, user_id: int, skip: int = 0, limit: int = 50) -> List[Dict]:
    """Get user's favorites list with movie details"""
    try:
        items = db.query(Favorite).filter(
            Favorite.user_id == user_id
        ).order_by(
            desc(Favorite.added_at)
        ).offset(skip).limit(limit).all()
        
        # Get full movie details
        result = []
        for item in items:
            movie = db.query(models.Movie).filter(models.Movie.movie_id == item.movie_id).first()
            if movie:
                result.append({
                    "id": item.id,
                    "user_id": item.user_id,
                    "movie_id": item.movie_id,
                    "added_at": item.added_at,
                    "movie": movie
                })
        
        return result
        
    except Exception as e:
        logger.error(f"Error getting favorites: {e}")
        return []

# User preferences functions
def update_user_preferences(db: Session, user_id: int, preferences: Dict) -> Optional[UserPreference]:
    """Update or create user preferences"""
    try:
        # Get existing preferences or create new
        user_prefs = db.query(UserPreference).filter(
            UserPreference.user_id == user_id
        ).first()
        
        if not user_prefs:
            user_prefs = UserPreference(user_id=user_id)
            db.add(user_prefs)
        
        # Update fields
        if "preferred_genres" in preferences:
            user_prefs.preferred_genres = preferences["preferred_genres"]
            
        if "preferred_era" in preferences:
            user_prefs.preferred_era = preferences["preferred_era"]
            
        if "preferred_directors" in preferences:
            user_prefs.preferred_directors = preferences["preferred_directors"]
            
        if "max_movie_length" in preferences:
            user_prefs.max_movie_length = preferences["max_movie_length"]
            
        user_prefs.updated_at = datetime.datetime.now(datetime.UTC)
        
        db.commit()
        db.refresh(user_prefs)
        return user_prefs
        
    except Exception as e:
        logger.error(f"Error updating user preferences: {e}")
        db.rollback()
        return None

def get_user_preferences(db: Session, user_id: int) -> Optional[UserPreference]:
    """Get user preferences"""
    try:
        return db.query(UserPreference).filter(
            UserPreference.user_id == user_id
        ).first()
        
    except Exception as e:
        logger.error(f"Error getting user preferences: {e}")
        return None

# Friend functions
def send_friend_request(db: Session, user_id: int, friend_id: int) -> Optional[Friend]:
    """Send a friend request with improved logic"""
    try:
        # Prevent self-friending
        if user_id == friend_id:
            logger.error("Cannot send friend request to self")
            return None
        
        # Verify both users exist
        sender = db.query(models.User).filter(models.User.user_id == user_id).first()
        recipient = db.query(models.User).filter(models.User.user_id == friend_id).first()
        
        if not sender or not recipient:
            logger.error(f"User not found: sender={bool(sender)}, recipient={bool(recipient)}")
            return None
        
        # Check for existing relationship (in either direction)
        existing = db.query(Friend).filter(
            ((Friend.user_id == user_id) & (Friend.friend_id == friend_id)) |
            ((Friend.user_id == friend_id) & (Friend.friend_id == user_id))
        ).first()
        
        if existing:
            # If already accepted, nothing to do
            if existing.status == "accepted":
                return existing
                
            # If blocked, respect that
            if existing.status == "blocked":
                logger.info(f"Friend request blocked: {user_id} -> {friend_id}")
                return None
                
            # If pending, update timestamp to bump it
            if existing.status == "pending":
                existing.updated_at = datetime.datetime.now(datetime.UTC)
                db.commit()
                db.refresh(existing)
                return existing
                
            # If rejected previously, change to pending
            if existing.status == "rejected":
                existing.status = "pending"
                existing.updated_at = datetime.datetime.now(datetime.UTC)
                db.commit()
                db.refresh(existing)
                return existing
        
        # Create new friend request
        friend_request = Friend(
            user_id=user_id,
            friend_id=friend_id,
            status="pending"
        )
        
        db.add(friend_request)
        db.commit()
        db.refresh(friend_request)
        return friend_request
        
    except Exception as e:
        logger.error(f"Error sending friend request: {e}")
        db.rollback()
        return None

def update_friend_status(db: Session, friend_id: int, user_id: int, status: str) -> Optional[Friend]:
    """Update friend request status"""
    try:
        # Find the friend request
        friend_request = db.query(Friend).filter(
            Friend.user_id == friend_id,
            Friend.friend_id == user_id,
            Friend.status == "pending"
        ).first()
        
        if not friend_request:
            logger.error(f"Friend request not found")
            return None
        
        # Update status
        if status in ["accepted", "rejected", "blocked"]:
            friend_request.status = status
            friend_request.updated_at = datetime.datetime.now(datetime.UTC)
            
            # For accepted requests, create a reverse relationship
            if status == "accepted":
                # Check if reverse relationship exists
                reverse = db.query(Friend).filter(
                    Friend.user_id == user_id,
                    Friend.friend_id == friend_id
                ).first()
                
                if not reverse:
                    # Create reverse relationship
                    reverse = Friend(
                        user_id=user_id,
                        friend_id=friend_id,
                        status="accepted"
                    )
                    db.add(reverse)
            
            db.commit()
            db.refresh(friend_request)
            return friend_request
        else:
            logger.error(f"Invalid friend status: {status}")
            return None
        
    except Exception as e:
        logger.error(f"Error updating friend status: {e}")
        db.rollback()
        return None

def get_friend_requests(db: Session, user_id: int) -> List[Dict]:
    """Get pending friend requests for a user"""
    try:
        requests = db.query(Friend).filter(
            Friend.friend_id == user_id,
            Friend.status == "pending"
        ).all()
        
        # Get user details for each request
        result = []
        for req in requests:
            user = db.query(models.User).filter(models.User.user_id == req.user_id).first()
            if user:
                result.append({
                    "id": req.id,
                    "user_id": req.user_id,
                    "status": req.status,
                    "created_at": req.created_at,
                    "user": {
                        "user_id": user.user_id,
                        "username": user.username,
                        "email": user.email
                    }
                })
        
        return result
        
    except Exception as e:
        logger.error(f"Error getting friend requests: {e}")
        return []

def get_friends(db: Session, user_id: int) -> List[Dict]:
    """Get user's accepted friends with improved error handling"""
    try:
        friends = db.query(Friend).filter(
            Friend.user_id == user_id,
            Friend.status == "accepted"
        ).all()
        
        # Get user details for each friend
        result = []
        for friend in friends:
            user = db.query(models.User).filter(models.User.user_id == friend.friend_id).first()
            if user:
                result.append({
                    "id": friend.id,
                    "user_id": friend.friend_id,
                    "status": friend.status,
                    "created_at": friend.created_at,
                    "user": {
                        "user_id": user.user_id,
                        "username": user.username,
                        "email": user.email
                    }
                })
        
        return result
        
    except Exception as e:
        logger.error(f"Error getting friends: {e}")
        return []

# Shared recommendations functions
def share_recommendation(db: Session, user_id: int, recipient_id: int, movie_id: int, message: str = None) -> Optional[SharedRecommendation]:
    """Share a movie recommendation with another user"""
    try:
        # Create recommendation
        recommendation = SharedRecommendation(
            user_id=user_id,
            recipient_id=recipient_id,
            movie_id=movie_id,
            message=message
        )
        
        db.add(recommendation)
        db.commit()
        db.refresh(recommendation)
        return recommendation
        
    except Exception as e:
        logger.error(f"Error sharing recommendation: {e}")
        db.rollback()
        return None

def mark_recommendation_viewed(db: Session, recommendation_id: int, user_id: int) -> bool:
    """Mark a recommendation as viewed"""
    try:
        recommendation = db.query(SharedRecommendation).filter(
            SharedRecommendation.id == recommendation_id,
            SharedRecommendation.recipient_id == user_id
        ).first()
        
        if not recommendation:
            logger.error("Recommendation not found")
            return False
        
        recommendation.viewed = True
        db.commit()
        return True
        
    except Exception as e:
        logger.error(f"Error marking recommendation viewed: {e}")
        db.rollback()
        return False

def get_received_recommendations(db: Session, user_id: int, include_viewed: bool = False, limit: int = 50) -> List[Dict]:
    """Get recommendations received by a user"""
    try:
        query = db.query(SharedRecommendation).filter(
            SharedRecommendation.recipient_id == user_id
        )
        
        if not include_viewed:
            query = query.filter(SharedRecommendation.viewed == False)
        
        recommendations = query.order_by(
            desc(SharedRecommendation.created_at)
        ).limit(limit).all()
        
        # Get user and movie details
        result = []
        for rec in recommendations:
            movie = db.query(models.Movie).filter(models.Movie.movie_id == rec.movie_id).first()
            user = db.query(models.User).filter(models.User.user_id == rec.user_id).first()
            
            if movie and user:
                result.append({
                    "id": rec.id,
                    "user_id": rec.user_id,
                    "movie_id": rec.movie_id,
                    "message": rec.message,
                    "created_at": rec.created_at,
                    "viewed": rec.viewed,
                    "movie": {
                        "movie_id": movie.movie_id,
                        "title": movie.title,
                        "poster_url": movie.poster_url
                    },
                    "user": {
                        "user_id": user.user_id,
                        "username": user.username
                    }
                })
        
        return result
        
    except Exception as e:
        logger.error(f"Error getting recommendations: {e}")
        return []
