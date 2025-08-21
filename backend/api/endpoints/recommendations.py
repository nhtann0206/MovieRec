from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional, Dict
from sqlalchemy.orm import Session
import logging

from ...database.connection import get_db
from ...database.models import Movie, Genre
from ...recommender.hybrid_recommender import get_recommendations_for_user, get_similar_movies, get_movies_by_genre
from ...recommender.content_based import get_trending_movies as fetch_trending_movies
from ..models.schema import MovieResponse, MovieDetail  # Import Pydantic models for responses

# Configure logging
logger = logging.getLogger(__name__)

router = APIRouter()

# Helper function to convert Movie ORM objects to response dictionaries
def format_movie_response(movie: Movie) -> Dict:
    """Format a movie object for API response"""
    return {
        "movie_id": movie.movie_id,
        "title": movie.title,
        "description": movie.description,
        "release_year": movie.release_year or 0,  
        "rating": movie.rating,
        "poster_url": movie.poster_url or "",  
        "genres": [genre.name for genre in movie.genres] if movie.genres else []  # Convert Genre objects to strings
    }

# Helper function to ensure we always return a valid response
def ensure_valid_response(movies, error_message="No recommendations found"):
    """Ensure we never return None for a response that expects a list"""
    if not movies:
        # Return empty list instead of None or raise an exception
        return []  # or raise HTTPException(status_code=404, detail=error_message)
    return [format_movie_response(movie) for movie in movies]

@router.get("/user/{user_id}", response_model=List[MovieResponse])
async def get_user_recommendations(
    user_id: int,
    limit: int = Query(10, description="Maximum number of recommendations"),
    db: Session = Depends(get_db)
):
    """
    Get personalized movie recommendations for a user
    """
    recommendations = get_recommendations_for_user(db, user_id=user_id, limit=limit)
    
    # Use the helper function to ensure a valid response
    return ensure_valid_response(recommendations, "No recommendations found for this user")

@router.get("/similar/{movie_id}", response_model=List[MovieResponse])
async def get_similar_movie_recommendations(
    movie_id: int,
    limit: int = Query(10, description="Maximum number of similar movies"),
    db: Session = Depends(get_db)
):
    """
    Get movies similar to the specified movie
    """
    # First check if the movie exists
    movie = db.query(Movie).filter(Movie.movie_id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    
    # Create a new session to avoid transaction conflicts
    from ...database.connection import SessionLocal
    new_db = SessionLocal()
    
    try:
        # Get similar movies using a fresh session
        similar_movies = get_similar_movies(new_db, movie_id=movie_id, limit=limit)
        
        if not similar_movies:
            # Fallback to trending movies if no similar ones found
            similar_movies = fetch_trending_movies(new_db, limit=limit)
            
        if not similar_movies:
            return []  # Return empty list instead of error
        
        # Format the response to match the expected schema
        return [format_movie_response(movie) for movie in similar_movies]
        
    except Exception as e:
        logger.error(f"Error getting similar movies: {e}")
        # Return empty list instead of error
        return []
    finally:
        new_db.close()  # Always close the session

@router.get("/trending", response_model=List[MovieResponse])
async def get_trending_movies(
    time_window: str = Query("week", description="Time window: day, week, month"),
    limit: int = Query(10, description="Maximum number of trending movies"),
    genre: Optional[str] = None,
    min_year: int = Query(2000, description="Minimum release year"),
    db: Session = Depends(get_db)
):
    """
    Get currently trending movies with filtering
    """
    try:
        # Get trending movies
        trending = fetch_trending_movies(db, time_window=time_window, limit=limit*2, genre=genre)
        
        # Additional filtering for recent movies
        trending = [movie for movie in trending if not movie.release_year or movie.release_year >= min_year]
        
        # Format the response to match the expected schema
        return [format_movie_response(movie) for movie in trending][:limit]
    except Exception as e:
        logger.error(f"Error in trending movies: {e}")
        # Return empty list instead of error
        return []

@router.get("/genre/{genre}", response_model=List[MovieResponse])
async def get_movies_by_genre_route(
    genre: str,
    limit: int = Query(20, description="Maximum number of movies to return"),
    db: Session = Depends(get_db)
):
    """
    Get movies by genre
    """
    try:
        # Directly use the Session.query() approach
        movies = db.query(Movie).join(Movie.genres).filter(Genre.name == genre).order_by(Movie.rating.desc()).limit(limit).all()
        
        if not movies:
            logger.info(f"No movies found for genre: {genre}, using fallback method")
            # Try a second approach with get_movies_by_genre function
            movies = get_movies_by_genre(db, genre, limit=limit)
        
        # Format the response to match the expected schema
        return [format_movie_response(movie) for movie in movies]
    except Exception as e:
        logger.error(f"Error in genre endpoint: {e}")
        # Return empty list instead of error
        return []
