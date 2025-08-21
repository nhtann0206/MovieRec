from sqlalchemy.orm import Session
from sqlalchemy import func, desc
import numpy as np
from typing import List, Dict, Any, Optional
import logging
import datetime

# Import all models at the top level
from ..database.models import Movie, User, ViewHistory, MovieReview, Genre
from ..embeddings.vector_store import find_similar_movies, update_user_profile_embedding

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_content_based_recommendations(
    db: Session,
    user_id: int,
    limit: int = 10,
    exclude_ids: List[int] = None
) -> List[Movie]:
    """
    Get content-based movie recommendations for a user.
    
    Args:
        db: Database session
        user_id: ID of the user
        limit: Maximum number of recommendations to return
        exclude_ids: List of movie IDs to exclude (e.g., already watched)
        
    Returns:
        List of recommended movies
    """
    try:
        # Initialize exclude_ids if None
        if exclude_ids is None:
            exclude_ids = []
            
        # Get the user's watching history
        view_history = db.query(ViewHistory).filter(ViewHistory.user_id == user_id).all()
        
        # Add all watched movies to exclude_ids to prevent recommending already watched content
        for item in view_history:
            if item.movie_id not in exclude_ids:
                exclude_ids.append(item.movie_id)
        
        # Get user profile
        user = db.query(User).filter(User.user_id == user_id).first()
        
        # Use vector search if user has a profile embedding
        if user and user.profile_embedding:
            try:
                from ..embeddings.vector_store import find_similar_movies
                
                recommendations = find_similar_movies(
                    db, 
                    embedding=user.profile_embedding, 
                    limit=limit * 2,  # Get more than needed to account for filtering
                    exclude_ids=exclude_ids
                )
                
                if recommendations:
                    # Only return up to the requested limit
                    return recommendations[:limit]
            except Exception as e:
                logger.warning(f"Vector search failed, falling back to genre-based: {e}")
        
        # If no profile embedding or vector search failed, use genre preferences
        # Get preferred genres from user history
        watched_genres = {}
        for item in view_history:
            movie = db.query(Movie).filter(Movie.movie_id == item.movie_id).first()
            if movie and movie.genres:
                for genre in movie.genres:
                    watched_genres[genre.name] = watched_genres.get(genre.name, 0) + 1
        
        # Sort genres by frequency
        sorted_genres = sorted(watched_genres.items(), key=lambda x: x[1], reverse=True)
        top_genres = [genre for genre, _ in sorted_genres[:3]]
        
        # If we have preferred genres, get movies from those genres
        if top_genres:
            # Query movies in preferred genres that haven't been watched
            query = db.query(Movie).filter(~Movie.movie_id.in_(exclude_ids))
            
            # Join with genres and filter
            if top_genres:
                query = query.join(Movie.genres).filter(Genre.name.in_(top_genres))
                
            # Order by rating (highest first)
            recommendations = query.order_by(desc(Movie.rating)).limit(limit).all()
            
            if recommendations:
                return recommendations
        
        # Final fallback: just get recent popular movies the user hasn't watched
        recommendations = db.query(Movie).filter(
            ~Movie.movie_id.in_(exclude_ids)
        ).order_by(
            desc(Movie.release_year), 
            desc(Movie.rating)
        ).limit(limit).all()
        
        return recommendations
        
    except Exception as e:
        logger.error(f"Error getting content-based recommendations: {e}")
        return []

def get_user_favorite_genres(db: Session, user_id: int, top_n: int = 3) -> List[str]:
    """
    Get a user's favorite genres based on viewing history and reviews.
    
    Args:
        db: Database session
        user_id: ID of the user
        top_n: Number of top genres to return
        
    Returns:
        List of genre names
    """
    try:
        # Get genres from movies the user has watched
        view_genres = db.query(
            Genre.name,
            func.count(Genre.name).label('count')
        ).join(
            Genre.movies
        ).join(
            Movie.view_history
        ).filter(
            ViewHistory.user_id == user_id
        ).group_by(Genre.name)
        
        # Get genres from movies the user has reviewed positively
        review_genres = db.query(
            Genre.name,
            func.count(Genre.name).label('count')
        ).join(
            Genre.movies
        ).join(
            Movie.reviews
        ).filter(
            MovieReview.user_id == user_id,
            MovieReview.rating >= 7.0  # Consider ratings of 7+ as positive
        ).group_by(Genre.name)
        
        # Combine the results
        genre_counts = {}
        
        for genre, count in view_genres.all():
            genre_counts[genre] = genre_counts.get(genre, 0) + count
            
        for genre, count in review_genres.all():
            # Give more weight to reviewed genres
            genre_counts[genre] = genre_counts.get(genre, 0) + count * 2
            
        # Sort genres by count
        sorted_genres = sorted(genre_counts.items(), key=lambda x: x[1], reverse=True)
        
        # Return the top N genres
        return [genre for genre, _ in sorted_genres[:top_n]]
        
    except Exception as e:
        logger.error(f"Error getting user favorite genres: {e}")
        return []

def get_trending_movies(
    db: Session, 
    time_window: str = "week", 
    limit: int = 10, 
    genre: Optional[str] = None
) -> List[Movie]:
    """
    Get trending movies based on view count and ratings within a time window.
    
    Args:
        db: Database session
        time_window: Time window to consider ("day", "week", "month")
        limit: Maximum number of movies to return
        genre: Optional genre filter
        
    Returns:
        List of trending movies
    """
    try:
        # Calculate the start date based on the time window
        now = datetime.datetime.now(datetime.UTC)
        if time_window == "day":
            start_date = now - datetime.timedelta(days=1)
        elif time_window == "week":
            start_date = now - datetime.timedelta(weeks=1)
        else:  # month
            start_date = now - datetime.timedelta(days=30)
        
        # Start building the query - use base query for both paths
        base_query = db.query(Movie)
        
        # Apply genre filter if provided - but check if genre exists first
        if genre:
            # First check if genre exists
            genre_exists = db.query(Genre).filter(Genre.name == genre).first()
            if not genre_exists:
                logger.warning(f"Genre '{genre}' not found in database")
                # Return top rated movies instead
                return db.query(Movie).order_by(desc(Movie.rating)).limit(limit).all()
                
            # Apply genre filter
            base_query = base_query.join(Movie.genres).filter(Genre.name == genre)
        
        # Count views for each movie in the time window using imported func
        view_counts = db.query(
            ViewHistory.movie_id,
            func.count(ViewHistory.id).label('view_count')
        ).filter(
            ViewHistory.viewed_at >= start_date
        ).group_by(ViewHistory.movie_id).subquery()
        
        # Get average ratings for each movie in the time window using imported func
        rating_avgs = db.query(
            MovieReview.movie_id,
            func.avg(MovieReview.rating).label('avg_rating')
        ).filter(
            MovieReview.created_at >= start_date
        ).group_by(MovieReview.movie_id).subquery()
        
        # Join with view counts and ratings
        query = base_query.outerjoin(
            view_counts,
            Movie.movie_id == view_counts.c.movie_id
        ).outerjoin(
            rating_avgs,
            Movie.movie_id == rating_avgs.c.movie_id
        )
        
        # First get movies that have recent views
        viewed_movies = query.filter(view_counts.c.view_count.isnot(None)).order_by(
            desc(view_counts.c.view_count),
            desc(func.coalesce(rating_avgs.c.avg_rating, 0)),
            desc(Movie.rating)
        ).limit(limit).all()
        
        # Apply adult content filter
        inappropriate_keywords = ["xxx", "porn", "adult", "erotic", "sex"]
        clean_viewed_movies = [
            movie for movie in viewed_movies 
            if not any(keyword in movie.title.lower() for keyword in inappropriate_keywords)
        ]
        
        # If we don't have enough viewed movies, add highly rated movies
        if len(clean_viewed_movies) < limit:
            remaining_limit = limit - len(clean_viewed_movies)
            viewed_ids = [movie.movie_id for movie in clean_viewed_movies]
            
            # Use the same base query for consistency with any genre filtering
            remaining_query = base_query
            
            # Apply adult content filter
            for keyword in inappropriate_keywords:
                remaining_query = remaining_query.filter(~Movie.title.ilike(f"%{keyword}%"))
            
            if viewed_ids:
                remaining_query = remaining_query.filter(~Movie.movie_id.in_(viewed_ids))
            
            remaining_movies = remaining_query.order_by(desc(Movie.rating)).limit(remaining_limit).all()
            
            trending_movies = clean_viewed_movies + remaining_movies
            return trending_movies[:limit]
        
        return clean_viewed_movies
        
    except Exception as e:
        logger.error(f"Error getting trending movies: {e}")
        # Return top rated movies as fallback
        try:
            return db.query(Movie).order_by(desc(Movie.rating)).limit(limit).all()
        except:
            return []
