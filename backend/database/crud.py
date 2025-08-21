from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import List, Optional, Dict, Any
import datetime
import logging

# Import models - either directly or as an alias
from . import models  # Add this import
# Also keep your direct imports
from .models import User, Movie, Genre, Actor, MovieReview, ViewHistory

# Import Pydantic models for validation
from ..api.models.schema import UserCreate, MovieReviewCreate
from ..sentiment.analyzer import analyze_sentiment

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Movie operations
def get_movie(db: Session, movie_id: int):
    return db.query(models.Movie).filter(models.Movie.movie_id == movie_id).first()

def get_movies(
    db: Session, 
    skip: int = 0, 
    limit: int = 100, 
    genre: Optional[str] = None,
    year: Optional[int] = None,
    title_contains: Optional[str] = None  # Add this parameter
):
    query = db.query(models.Movie)
    
    # Apply filters if provided
    if genre:
        query = query.join(models.Movie.genres).filter(models.Genre.name == genre)
    
    if year:
        query = query.filter(models.Movie.release_year == year)
    
    # Add title_contains filter for test isolation
    if title_contains:
        query = query.filter(models.Movie.title.contains(title_contains))
    
    # Order by rating (highest first)
    query = query.order_by(desc(models.Movie.rating))
    
    return query.offset(skip).limit(limit).all()

def search_movies(
    db: Session, 
    query_text: str, 
    skip: int = 0, 
    limit: int = 20,
    use_vector: bool = True
):
    """Search for movies by title, description, or keywords"""
    
    # Create a fresh session to avoid transaction conflicts
    from .connection import SessionLocal
    fresh_db = SessionLocal()
    
    try:
        # Try vector search if enabled
        if use_vector:
            from ..embeddings.vector_store import search_by_embedding
            try:
                # Use the fresh session
                vector_results = search_by_embedding(fresh_db, query_text, limit=limit * 2)
                if vector_results and len(vector_results) > 0:
                    # Filter adult content
                    inappropriate_keywords = ["xxx", "porn", "adult", "erotic", "sex"]
                    filtered_results = [
                        movie for movie in vector_results 
                        if not any(keyword in movie.title.lower() for keyword in inappropriate_keywords)
                    ]
                    return filtered_results[:limit]
            except Exception as e:
                # Make sure to rollback on error
                fresh_db.rollback()
                logger.warning(f"Vector search failed, falling back to text search: {e}")
        
        # Fall back to text-based search
        search_query = f"%{query_text}%"
        
        # Add explicit filtering for adult content
        inappropriate_keywords = ["xxx", "porn", "adult", "erotic", "sex"]
        
        # Fresh query with fresh session
        query = fresh_db.query(Movie).filter(
            (Movie.title.ilike(search_query)) | 
            (Movie.description.ilike(search_query))
        )
        
        # Add adult content filters
        for keyword in inappropriate_keywords:
            query = query.filter(~Movie.title.ilike(f"%{keyword}%"))
        
        # Order by rating and get results
        direct_matches = query.order_by(
            desc(Movie.rating)
        ).offset(skip).limit(limit).all()
        
        return direct_matches
        
    except Exception as e:
        # Make sure to rollback on error
        fresh_db.rollback()
        logger.error(f"Error searching movies: {e}")
        return []
    finally:
        # Always close the fresh session
        fresh_db.close()

# User operations
def get_user_by_id(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.user_id == user_id).first()

def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """Get a user by email address"""
    try:
        return db.query(User).filter(User.email == email).first()
    except Exception as e:
        logger.error(f"Error getting user by email: {e}")
        return None

def get_user_by_username(db: Session, username: str) -> Optional[User]:
    """Get a user by username"""
    try:
        return db.query(User).filter(User.username == username).first()
    except Exception as e:
        logger.error(f"Error getting user by username: {e}")
        return None

def create_user(db: Session, user: UserCreate) -> Optional[User]:
    """Create a new user"""
    try:
        # Check if user with this email already exists
        existing_email = db.query(User).filter(User.email == user.email).first()
        if existing_email:
            # Delete existing user with this email if purge flag is set
            # This is for development/testing only - remove in production
            if settings.ALLOW_USER_OVERWRITE:
                logger.warning(f"Overwriting existing user with email {user.email}")
                db.delete(existing_email)
                db.commit()
            else:
                return None

        # Check if username is taken
        existing_username = db.query(User).filter(User.username == user.username).first()
        if existing_username:
            # Same overwrite logic for username
            if settings.ALLOW_USER_OVERWRITE:
                logger.warning(f"Overwriting existing user with username {user.username}")
                db.delete(existing_username)
                db.commit()
            else:
                return None

        # Create new user
        new_user = User(
            username=user.username,
            email=user.email,
        )
        
        # Set password
        new_user.set_password(user.password)
        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return new_user
        
    except Exception as e:
        logger.error(f"Error creating user: {e}")
        db.rollback()
        return None

# Viewing history operations
def add_movie_to_history(db: Session, user_id: int, movie_id: int):
    # Create history item
    history_item = models.ViewHistory(
        user_id=user_id,
        movie_id=movie_id,
        viewed_at=datetime.datetime.now(datetime.UTC)  # Fixed: Use timezone-aware datetime
    )
    
    # Add to database
    db.add(history_item)
    db.commit()
    db.refresh(history_item)
    return history_item

def get_user_viewing_history(db: Session, user_id: int, limit: int = 20):
    return db.query(models.ViewHistory).filter(
        models.ViewHistory.user_id == user_id
    ).order_by(desc(models.ViewHistory.viewed_at)).limit(limit).all()

# Review operations
def create_movie_review(db: Session, user_id: int, review: MovieReviewCreate):
    # Create review object
    db_review = models.MovieReview(
        user_id=user_id,
        movie_id=review.movie_id,
        review_text=review.review_text,
        rating=review.rating,
        created_at=datetime.datetime.now(datetime.UTC)  # Use timezone-aware datetime
    )
    
    # Analyze sentiment using Gemini LLM
    try:
        sentiment_result = analyze_sentiment(review.review_text)
        db_review.sentiment = sentiment_result.get("sentiment", "NEUTRAL")
        db_review.sentiment_score = sentiment_result.get("score", 0.0)
        db_review.sentiment_details = sentiment_result.get("details", {})
    except Exception as e:
        logger.error(f"Error analyzing sentiment: {e}")
        db_review.sentiment = "NEUTRAL"
        db_review.sentiment_score = 0.0
    
    # Add to database
    db.add(db_review)
    db.commit()
    db.refresh(db_review)
    return db_review

def get_user_reviews(db: Session, user_id: int, limit: int = 20):
    return db.query(models.MovieReview).filter(
        models.MovieReview.user_id == user_id
    ).order_by(desc(models.MovieReview.created_at)).limit(limit).all()

# Search history operations
def log_search_query(
    db: Session, 
    user_id: Optional[int], 
    query_text: str,
    results_count: int = 0,
    results_clicked: List[int] = None
):
    if results_clicked is None:
        results_clicked = []
        
    # Create search history item
    search_item = models.SearchHistory(
        user_id=user_id,
        query_text=query_text,
        timestamp=datetime.datetime.now(datetime.UTC),  # Use timezone-aware datetime
        results_count=results_count,
        results_clicked={"movie_ids": results_clicked}
    )
    
    # Add to database
    db.add(search_item)
    db.commit()
    db.refresh(search_item)
    return search_item
