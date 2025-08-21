from sqlalchemy.orm import Session
from sqlalchemy import desc, text, func
import numpy as np
from typing import List, Dict, Any, Optional
import logging

from ..database.models import Movie, User, MovieReview, ViewHistory
from ..embeddings.vector_store import find_similar_movies
from .content_based import get_content_based_recommendations
from .collaborative import get_collaborative_recommendations

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_recommendations_for_user(db: Session, user_id: int, limit: int = 10) -> List[Movie]:
    """
    Get personalized movie recommendations for a user using a hybrid approach.
    
    The hybrid approach combines:
    1. Content-based filtering (based on movie embeddings)
    2. Collaborative filtering (based on user-movie interactions)
    3. Sentiment analysis (from reviews)
    
    Args:
        db: Database session
        user_id: ID of the user to get recommendations for
        limit: Maximum number of recommendations to return
        
    Returns:
        List of recommended movies
    """
    try:
        # Get user from database
        user = db.query(User).filter(User.user_id == user_id).first()
        if not user:
            logger.error(f"User with ID {user_id} not found")
            return []
        
        # Get movies the user has already seen
        watched_movie_ids = [vh.movie_id for vh in db.query(ViewHistory.movie_id).filter(
            ViewHistory.user_id == user_id
        ).all()]
        
        # Step 1: Get content-based recommendations
        content_recs = get_content_based_recommendations(
            db, 
            user_id=user_id, 
            limit=limit * 2,  # Get more than we need for hybrid blending
            exclude_ids=watched_movie_ids
        )
        content_rec_ids = [movie.movie_id for movie in content_recs]
        
        # Step 2: Get collaborative recommendations
        collab_recs = get_collaborative_recommendations(
            db, 
            user_id=user_id,
            limit=limit * 2,  # Get more than we need for hybrid blending
            exclude_ids=watched_movie_ids
        )
        collab_rec_ids = [movie.movie_id for movie in collab_recs]
        
        # Step 3: Blend recommendations
        # Simple approach: alternate between content and collaborative recommendations
        blended_movie_ids = []
        for i in range(max(len(content_rec_ids), len(collab_rec_ids))):
            if i < len(content_rec_ids):
                if content_rec_ids[i] not in blended_movie_ids:
                    blended_movie_ids.append(content_rec_ids[i])
            
            if i < len(collab_rec_ids):
                if collab_rec_ids[i] not in blended_movie_ids:
                    blended_movie_ids.append(collab_rec_ids[i])
            
            if len(blended_movie_ids) >= limit:
                break
        
        # Get the movies from the database
        recommended_movies = db.query(Movie).filter(
            Movie.movie_id.in_(blended_movie_ids[:limit])
        ).all()
        
        # Sort them in the same order as the blended_movie_ids
        sorted_recommendations = sorted(
            recommended_movies,
            key=lambda movie: blended_movie_ids.index(movie.movie_id)
        )
        
        return sorted_recommendations
        
    except Exception as e:
        logger.error(f"Error getting recommendations for user: {e}")
        return []

def get_similar_movies(db: Session, movie_id: int, limit: int = 10) -> List[Movie]:
    """
    Get movies similar to the specified movie based on content similarity.
    """
    try:
        # Check if a transaction is already active
        in_transaction = db.in_transaction()
        
        # Get the reference movie without using a new transaction
        reference_movie = db.query(Movie).filter(Movie.movie_id == movie_id).first()
        if not reference_movie:
            logger.error(f"Movie with ID {movie_id} not found")
            return []
        
        # If the movie doesn't have an embedding, try generating one
        if reference_movie.description_embedding is None:
            from ..embeddings.vector_store import store_movie_embedding
            try:
                # Only start a new transaction if one isn't already active
                if not in_transaction:
                    with db.begin():
                        success = store_movie_embedding(db, movie_id)
                else:
                    success = store_movie_embedding(db, movie_id)
                
                if not success:
                    logger.warning(f"Failed to generate embedding for movie {movie_id}")
            except Exception as e:
                logger.error(f"Error generating embedding: {e}")
                # Continue with reference movie to use genre fallback
        
        # Collect genres for fallback
        genres = reference_movie.genres
        
        # Try vector search first if embedding exists
        has_embedding = reference_movie.description_embedding is not None
        if has_embedding:
            from ..embeddings.vector_store import find_similar_movies as vector_find_similar
            try:
                # Use the vector search function which now handles transactions properly
                similar_movies = vector_find_similar(
                    db,
                    embedding=reference_movie.description_embedding,
                    limit=limit,
                    exclude_ids=[movie_id]
                )
                
                if similar_movies:
                    return similar_movies
                
                # If no results, fall through to genre-based similarity
                logger.info("Vector search found no results, using genre-based fallback")
                
            except Exception as e:
                # Only rollback if we're not in a parent transaction
                if not in_transaction:
                    db.rollback()
                logger.error(f"Vector search failed, using genre-based fallback: {e}")
        
        # Fall back to genre-based similarity
        if in_transaction:
            # Create a savepoint for genre-based search
            db.execute(text("SAVEPOINT genre_search"))
            try:
                # Use local reference to the function in the same file
                return get_movies_by_genre(db, genres, limit, [movie_id])
            except Exception as e:
                db.execute(text("ROLLBACK TO SAVEPOINT genre_search"))
                # Final fallback - just get popular movies
                return db.query(Movie).filter(Movie.movie_id != movie_id).order_by(desc(Movie.rating)).limit(limit).all()
        else:
            # Use our own transaction
            with db.begin():
                # Use local reference to the function in the same file
                return get_movies_by_genre(db, genres, limit, [movie_id])
        
    except Exception as e:
        # Only rollback if we're not in a parent transaction
        if not db.in_transaction():
            db.rollback()
        logger.error(f"Error getting similar movies: {e}")
        
        # Last resort fallback
        try:
            with db.begin():
                return db.query(Movie).filter(Movie.movie_id != movie_id).order_by(desc(Movie.rating)).limit(limit).all()
        except Exception:
            return []

def get_trending_movies(db: Session, time_window: str = "week", limit: int = 10, genre: Optional[str] = None, title_contains: Optional[str] = None) -> List[Movie]:
    """
    Get currently trending movies based on recent views and ratings.
    
    Args:
        db: Database session
        time_window: Time window to consider ("day", "week", "month")
        limit: Maximum number of movies to return
        genre: Optional genre filter
        title_contains: Optional filter to include only movies with this string in their title (for testing)
        
    Returns:
        List of trending movies
    """
    import datetime
    try:
        # Calculate the start date based on the time window
        now = datetime.datetime.now(datetime.UTC)  # Use UTC timezone
        if time_window == "day":
            start_date = now - datetime.timedelta(days=1)
        elif time_window == "week":
            start_date = now - datetime.timedelta(weeks=1)
        else:  # month
            start_date = now - datetime.timedelta(days=30)
        
        # Count views for each movie in the time window using module-level func
        view_counts = db.query(
            ViewHistory.movie_id,
            func.count(ViewHistory.id).label('view_count')
        ).filter(
            ViewHistory.viewed_at >= start_date
        ).group_by(ViewHistory.movie_id).subquery()
        
        # Get average ratings for each movie in the time window
        rating_avgs = db.query(
            MovieReview.movie_id,
            func.avg(MovieReview.rating).label('avg_rating')
        ).filter(
            MovieReview.created_at >= start_date
        ).group_by(MovieReview.movie_id).subquery()
        
        # Start building the query
        query = db.query(Movie)
        
        # Apply genre filter if provided
        if genre:
            from ..database.models import Genre
            query = query.join(Movie.genres).filter(Genre.name == genre)
        
        # Apply title filter if provided (for test isolation)
        if title_contains:
            query = query.filter(Movie.title.contains(title_contains))
        
        # Try to get any movies, even if there are no views or ratings
        # This ensures we always return something
        if db.query(Movie).count() == 0:
            logger.warning("No movies found in database")
            return []
            
        # First try to get movies with recent views
        with_views = query.outerjoin(
            view_counts,
            Movie.movie_id == view_counts.c.movie_id
        ).outerjoin(
            rating_avgs,
            Movie.movie_id == rating_avgs.c.movie_id
        ).filter(view_counts.c.view_count.isnot(None)).order_by(
            desc(view_counts.c.view_count),
            desc(func.coalesce(rating_avgs.c.avg_rating, 0)),
            desc(Movie.rating)
        ).limit(limit).all()
        
        # If we found enough movies with views, return them
        if len(with_views) >= limit:
            return with_views
            
        # Otherwise, fill in with popular movies
        needed = limit - len(with_views)
        viewed_ids = [m.movie_id for m in with_views]
        
        # Get movies ordered by rating that haven't been viewed recently
        popular = db.query(Movie).filter(
            ~Movie.movie_id.in_(viewed_ids) if viewed_ids else True
        ).order_by(desc(Movie.rating)).limit(needed).all()
        
        # Combine the results
        return with_views + popular
        
    except Exception as e:
        logger.error(f"Error getting trending movies: {e}")
        
        # Fallback to any movies sorted by rating
        try:
            return db.query(Movie).order_by(desc(Movie.rating)).limit(limit).all()
        except Exception:
            logger.exception("Fallback query also failed")
            return []

def get_movies_by_genre(db: Session, genres, limit: int = 10, exclude_ids: List[int] = None) -> List[Movie]:
    """
    Get movie recommendations by genre.
    
    Args:
        db: Database session
        genres: Genre or list of genres to filter by
        limit: Maximum number of movies to return
        exclude_ids: List of movie IDs to exclude
        
    Returns:
        List of recommended movies
    """
    from ..database.models import Genre
    
    try:
        if exclude_ids is None:
            exclude_ids = []
            
        # Start building the query
        query = db.query(Movie)
        
        # Handle different types of genre input
        if isinstance(genres, list):
            # If we have a list of Genre objects
            genre_names = [g.name for g in genres if hasattr(g, 'name')]
            
            if genre_names:
                query = query.join(Movie.genres).filter(Genre.name.in_(genre_names))
        elif hasattr(genres, 'name'):
            # Single Genre object
            query = query.join(Movie.genres).filter(Genre.name == genres.name)
        elif isinstance(genres, str):
            # Single genre name string
            query = query.join(Movie.genres).filter(Genre.name == genres)
        
        # Exclude movies by ID
        if exclude_ids:
            query = query.filter(~Movie.movie_id.in_(exclude_ids))
        
        # Order by rating (highest first)
        query = query.order_by(Movie.rating.desc())
        
        # Get the results
        return query.limit(limit).all()
        
    except Exception as e:
        logger.error(f"Error getting movies by genre: {e}")
        return []

# Make sure any direct usage of Movie.actors is correctly accessing the relationship
# Specifically check for any references to actors that might need to be updated
# This is needed if there are any direct access to the actors relationship in this file

# For example, if there's code like:
# actors = movie.actors
# make sure it's working with the correct relationship name