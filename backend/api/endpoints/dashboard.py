from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
import datetime

from ...database.connection import get_db
from ...database.models import User, Movie, ViewHistory
from ...utils.auth import get_current_user
from ..models.schema import MovieResponse, ContinueWatchingItem, DashboardData
from ...recommender.hybrid_recommender import get_trending_movies
from ...recommender.content_based import get_content_based_recommendations
from ..endpoints.movies import format_movie_response

router = APIRouter()

def get_continue_watching(db: Session, user_id: int, limit: int = 10) -> List[Dict]:
    """Get movies that the user has started but not finished watching"""
    try:
        # Get partially watched movies (progress > 0 and < 1.0)
        items = db.query(ViewHistory).filter(
            ViewHistory.user_id == user_id,
            ViewHistory.watch_progress > 0,
            ViewHistory.watch_progress < 1.0
        ).order_by(
            desc(ViewHistory.viewed_at)
        ).limit(limit).all()
        
        # Get full movie details
        result = []
        for item in items:
            movie = db.query(Movie).filter(Movie.movie_id == item.movie_id).first()
            if movie:
                result.append({
                    "movie": format_movie_response(movie),
                    "progress": item.watch_progress,
                    "last_watched": item.viewed_at
                })
        
        return result
        
    except Exception as e:
        print(f"Error getting continue watching: {e}")
        return []

def get_time_of_day_recommendations(db: Session, user_id: int, limit: int = 10) -> List[Dict]:
    """Get recommendations based on time of day"""
    # Get current hour (in 24-hour format)
    now = datetime.datetime.now()
    hour = now.hour
    
    # Get user's previously watched movies
    watched_movie_ids = [vh.movie_id for vh in db.query(ViewHistory.movie_id).filter(
        ViewHistory.user_id == user_id
    ).all()]
    
    # Morning (6-11): Lighter content, documentaries, family-friendly
    if 6 <= hour < 12:
        # Get family-friendly movies with higher ratings
        from sqlalchemy import desc
        
        # Try to get by genre first
        family_movies = get_trending_movies(db, genre="Family", limit=limit)
        documentary_movies = get_trending_movies(db, genre="Documentary", limit=limit)
        
        # Combine and filter already watched
        combined = family_movies + documentary_movies
        result = [m for m in combined if m.movie_id not in watched_movie_ids][:limit]
        
        if result:
            return [format_movie_response(movie) for movie in result]
    
    # Afternoon (12-17): Adventure, action
    elif 12 <= hour < 18:
        action_movies = get_trending_movies(db, genre="Action", limit=limit)
        adventure_movies = get_trending_movies(db, genre="Adventure", limit=limit)
        
        combined = action_movies + adventure_movies
        result = [m for m in combined if m.movie_id not in watched_movie_ids][:limit]
        
        if result:
            return [format_movie_response(movie) for movie in result]
    
    # Evening (18-22): Drama, romance, comedy
    elif 18 <= hour < 23:
        drama_movies = get_trending_movies(db, genre="Drama", limit=limit//3)
        romance_movies = get_trending_movies(db, genre="Romance", limit=limit//3)
        comedy_movies = get_trending_movies(db, genre="Comedy", limit=limit//3)
        
        combined = drama_movies + romance_movies + comedy_movies
        result = [m for m in combined if m.movie_id not in watched_movie_ids][:limit]
        
        if result:
            return [format_movie_response(movie) for movie in result]
    
    # Late night (23-5): Thrillers, horror, sci-fi
    else:
        thriller_movies = get_trending_movies(db, genre="Thriller", limit=limit//3)
        horror_movies = get_trending_movies(db, genre="Horror", limit=limit//3)
        scifi_movies = get_trending_movies(db, genre="Science Fiction", limit=limit//3)
        
        combined = thriller_movies + horror_movies + scifi_movies
        result = [m for m in combined if m.movie_id not in watched_movie_ids][:limit]
        
        if result:
            return [format_movie_response(movie) for movie in result]
    
    # Fallback to personalized recommendations
    recs = get_content_based_recommendations(db, user_id, limit, watched_movie_ids)
    return [format_movie_response(movie) for movie in recs]

def get_seasonal_recommendations(db: Session, limit: int = 10) -> List[Dict]:
    """Get seasonal movie recommendations based on current month"""
    now = datetime.datetime.now()
    month = now.month
    
    seasonal_genres = {
        # Winter
        12: ["Family", "Fantasy"],  # Christmas themes
        1: ["Drama", "Documentary"],  # Award season
        2: ["Romance", "Comedy"],  # Valentine's Day
        
        # Spring
        3: ["Adventure", "Fantasy"],
        4: ["Documentary", "Drama"],  # Earth Day
        5: ["Action", "Adventure"],  # Summer blockbuster season begins
        
        # Summer
        6: ["Action", "Adventure"],
        7: ["Action", "Science Fiction"],
        8: ["Family", "Comedy"],
        
        # Fall
        9: ["Drama", "Documentary"],  # Film festival season
        10: ["Horror", "Thriller"],  # Halloween
        11: ["Family", "Comedy"]  # Thanksgiving
    }
    
    genres = seasonal_genres.get(month, ["Drama", "Comedy"])
    
    # Get movies from the seasonal genres
    results = []
    for genre in genres:
        genre_movies = get_trending_movies(db, genre=genre, limit=limit//2)
        results.extend(genre_movies)
    
    # Limit and format
    return [format_movie_response(movie) for movie in results[:limit]]

@router.get("/personalized", response_model=DashboardData)
async def get_personalized_dashboard(
    limit: int = Query(10, description="Maximum number of items per section"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get personalized dashboard data for the current user including:
    - Continue watching
    - Time-of-day based recommendations
    - Trending now
    - Seasonal recommendations
    """
    # Get continue watching list
    continue_watching = get_continue_watching(db, current_user.user_id, limit)
    
    # Get time-based recommendations
    recommendations = get_time_of_day_recommendations(db, current_user.user_id, limit)
    
    # Get trending movies
    trending = get_trending_movies(db, limit=limit)
    trending_formatted = [format_movie_response(movie) for movie in trending]
    
    # Get seasonal recommendations
    seasonal = get_seasonal_recommendations(db, limit)
    
    return {
        "continue_watching": continue_watching,
        "recommendations": recommendations,
        "trending_now": trending_formatted,
        "seasonal_picks": seasonal
    }
