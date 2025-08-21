from fastapi import APIRouter, Depends, HTTPException, Body, Query, Path
from typing import List, Optional, Dict
from sqlalchemy.orm import Session
import datetime

from ...database.connection import get_db
from ...database.models import User, MovieReview as DbMovieReview, ViewHistory, Movie
from ...database.crud import (
    get_user_by_id, 
    get_user_reviews, 
    get_user_viewing_history,
    add_movie_to_history,
    create_movie_review
)
from ..models.schema import UserResponse, MovieReview, ViewHistoryItem
from ..models.schema import MovieReviewCreate, MovieResponse
from ...utils.auth import get_current_user

router = APIRouter()

# Helper function for formatting Movie objects consistently across endpoints
def format_movie_response(movie: Movie) -> Dict:
    """Format a movie object for API response"""
    return {
        "movie_id": movie.movie_id,
        "title": movie.title,
        "description": movie.description,
        "release_year": movie.release_year or 0,  # Default value if None
        "rating": movie.rating,
        "poster_url": movie.poster_url or "",  # Default empty string if None
        "genres": [genre.name for genre in movie.genres] if movie.genres else []  # Convert Genre objects to strings
    }

@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int = Path(..., description="User ID to retrieve"),
    db: Session = Depends(get_db)
):
    """Get user by ID"""
    user = get_user_by_id(db, user_id)
    if not user:
        # Instead of implicitly returning None, raise an exception
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.get("/{user_id}/reviews", response_model=List[MovieReview])
async def get_reviews(
    user_id: int = Path(..., description="User ID"),
    skip: int = Query(0, description="Skip first N records"),
    limit: int = Query(10, description="Limit the number of records returned"),
    db: Session = Depends(get_db)
):
    """Get reviews by a specific user"""
    # Check if user exists
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    reviews = get_user_reviews(db, user_id, limit=limit)
    return reviews

@router.post("/{user_id}/reviews", response_model=MovieReview)
async def create_review(
    user_id: int = Path(..., description="User ID"),
    review: MovieReviewCreate = Body(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a review for a movie"""
    # Ensure user can only review as themselves
    if current_user.user_id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to create reviews for this user")
        
    # Create the review
    db_review = create_movie_review(db, user_id, review)
    return db_review

@router.get("/{user_id}/history", response_model=List[Dict])
async def get_history(
    user_id: int = Path(..., description="User ID"),
    skip: int = Query(0, description="Skip first N records"),
    limit: int = Query(20, description="Limit the number of records returned"),
    db: Session = Depends(get_db)
):
    """Get viewing history for a user"""
    # Check if user exists
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    # Get viewing history with movies
    history_items = db.query(ViewHistory).filter(
        ViewHistory.user_id == user_id
    ).order_by(
        ViewHistory.viewed_at.desc()
    ).offset(skip).limit(limit).all()
    
    # Format the response
    result = []
    for item in history_items:
        # Fetch the movie with all its relationships
        movie = db.query(Movie).filter(Movie.movie_id == item.movie_id).first()
        
        if movie:
            result.append({
                "id": item.id,
                "user_id": item.user_id,
                "movie_id": item.movie_id,
                "viewed_at": item.viewed_at,
                "movie": format_movie_response(movie)  # Use the helper function
            })
    
    return result

@router.post("/{user_id}/history", status_code=201)
async def add_history(
    user_id: int = Path(..., description="User ID"),
    movie_id: int = Body(..., embed=True),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add a movie to user's viewing history"""
    # Ensure user can only add to their own history
    if current_user.user_id != user_id:
        raise HTTPException(status_code=403, detail="Not authorized to update this user's history")
        
    # Add to history
    history_item = add_movie_to_history(db, user_id, movie_id)
    
    if not history_item:
        raise HTTPException(status_code=404, detail="Failed to add movie to history")
        
    # Format response with proper serialization
    movie = db.query(Movie).filter(Movie.movie_id == movie_id).first()
    
    return {
        "id": history_item.id,
        "user_id": history_item.user_id,
        "movie_id": history_item.movie_id,
        "viewed_at": history_item.viewed_at,
        "movie": format_movie_response(movie) if movie else None
    }
