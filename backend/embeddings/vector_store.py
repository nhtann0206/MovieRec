from sqlalchemy import text, desc, func
from sqlalchemy.orm import Session
from sqlalchemy.exc import ProgrammingError, OperationalError
import numpy as np
from typing import List, Dict, Any, Optional
import logging
from pgvector.sqlalchemy import Vector  # Import Vector type

from ..database.models import Movie, User
from .embedder import get_embedding, get_movie_embedding

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Helper function to truncate vector representation for logging
def format_vector_for_log(vector, max_items=5):
    """Format a vector for logging by truncating its representation"""
    if vector is None:
        return "None"
    
    if hasattr(vector, 'tolist') and callable(getattr(vector, 'tolist')):
        vector = vector.tolist()
    
    if not isinstance(vector, list):
        return str(vector)
    
    if len(vector) <= max_items * 2:
        return str(vector)
    
    # Show first and last few elements
    first_part = str(vector[:max_items]).rstrip(']')
    last_part = str(vector[-max_items:]).lstrip('[')
    return f"{first_part}, ... ({len(vector) - max_items*2} more) ..., {last_part}"

def store_movie_embedding(db: Session, movie_id: int) -> bool:
    """
    Generate and store embedding for a movie.
    
    Args:
        db: Database session
        movie_id: ID of the movie to generate embedding for
        
    Returns:
        True if successful, False otherwise
    """
    try:
        # Get movie from database
        movie = db.query(Movie).filter(Movie.movie_id == movie_id).first()
        if not movie:
            logger.error(f"Movie with ID {movie_id} not found")
            return False
            
        # Generate embedding
        embedding = get_movie_embedding(movie.title, movie.description)
        
        # Store embedding in database
        movie.description_embedding = embedding
        db.commit()
        
        logger.info(f"Stored embedding for movie: {movie.title}")
        return True
        
    except Exception as e:
        logger.error(f"Error storing movie embedding for ID {movie_id}: {str(e)[:200]}")
        db.rollback()
        return False

def update_user_profile_embedding(db: Session, user_id: int) -> bool:
    """
    Update the embedding vector for a user's profile based on their 
    viewing history, reviews, and favorites.
    
    Args:
        db: Database session
        user_id: ID of the user to update
        
    Returns:
        Boolean indicating success
    """
    try:
        from .embedder import get_embedding
        from ..database.models import User, ViewHistory, MovieReview, Favorite, Movie
        from sqlalchemy import desc
        
        # Get the user
        user = db.query(User).filter(User.user_id == user_id).first()
        if not user:
            logger.error(f"User with ID {user_id} not found")
            return False
        
        # Get the user's positive movie reviews (rating >= 7)
        positive_reviews = db.query(MovieReview).filter(
            MovieReview.user_id == user_id,
            MovieReview.rating >= 7
        ).order_by(desc(MovieReview.created_at)).limit(10).all()
        
        # Get the user's recently viewed movies
        recent_views = db.query(ViewHistory).filter(
            ViewHistory.user_id == user_id
        ).order_by(desc(ViewHistory.viewed_at)).limit(10).all()
        
        # Get the user's favorites
        favorites = db.query(Favorite).filter(
            Favorite.user_id == user_id
        ).order_by(desc(Favorite.added_at)).limit(10).all()
        
        # Collect movie IDs from all sources - prioritize favorites and positive reviews
        movie_ids = set()
        
        # First add favorites (highest priority)
        for fav in favorites:
            movie_ids.add(fav.movie_id)
            
        # Then add positively reviewed movies
        for review in positive_reviews:
            movie_ids.add(review.movie_id)
        
        # Finally add recently viewed movies
        for view in recent_views:
            movie_ids.add(view.movie_id)
        
        if not movie_ids:
            logger.info(f"No movie history found for user {user_id}")
            return False
            
        # Get the full movie details for these IDs
        movies = db.query(Movie).filter(Movie.movie_id.in_(movie_ids)).all()
        if not movies:
            logger.info(f"No valid movies found in user {user_id}'s history")
            return False
            
        # Create a text representation of the user's preferences
        preference_text = "User preferences: "
        
        # Extract genres and create a frequency count
        genre_counts = {}
        movie_descriptions = []
        
        for movie in movies:
            # Add movie title and description
            movie_descriptions.append(f"{movie.title}: {movie.description}")
            
            # Count genre occurrences
            for genre in movie.genres:
                genre_counts[genre.name] = genre_counts.get(genre.name, 0) + 1
        
        # Add top 5 genres to preference text
        sorted_genres = sorted(genre_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        preference_text += "Favorite genres: " + ", ".join([genre for genre, _ in sorted_genres]) + ". "
        
        # Add condensed movie information
        preference_text += "Liked movies: " + " ".join(movie_descriptions[:5])
        
        # Generate embedding for the user's preferences
        try:
            embedding = get_embedding(preference_text)
            
            # Update the user's profile embedding in the database
            user.profile_embedding = embedding
            db.commit()
            
            logger.info(f"Updated profile embedding for user {user_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error generating embedding for user {user_id}: {e}")
            db.rollback()
            return False
            
    except Exception as e:
        logger.error(f"Error updating user profile embedding: {e}")
        db.rollback()
        return False

def is_pgvector_available(db: Session) -> bool:
    """Check if pgvector extension is available and working correctly"""
    try:
        # Simple query to check if extension exists
        result = db.execute(text("SELECT 1 FROM pg_extension WHERE extname = 'vector'"))
        extension_exists = result.fetchone() is not None
        
        if not extension_exists:
            logger.warning("pgvector extension is not installed")
            return False
            
        # Test the extension with a simple operation that doesn't use array_length
        try:
            # This tests vector creation and comparison without using array_length
            db.execute(text("SELECT '[1,2,3]'::vector <=> '[4,5,6]'::vector"))
            return True
        except Exception as e:
            logger.warning(f"pgvector operators not working correctly: {e}")
            return False
            
    except Exception as e:
        logger.warning(f"Error checking pgvector availability: {e}")
        return False

def find_similar_movies(db: Session, embedding: List[float], limit: int = 10, exclude_ids: List[int] = None) -> List[Movie]:
    """
    Find movies similar to the given embedding using cosine similarity or fallback methods.
    """
    if exclude_ids is None:
        exclude_ids = []
    
    # Make a tuple for SQL query
    exclude_tuple = tuple(exclude_ids) if exclude_ids else (-1,)
    
    # Create a fresh session to avoid transaction conflicts
    from ..database.connection import SessionLocal
    fresh_db = SessionLocal()
    
    try:
        # First try vector search if pgvector is available
        if is_pgvector_available(fresh_db):
            try:
                # Convert numpy array to a list if needed
                if hasattr(embedding, 'tolist'):
                    embedding = embedding.tolist()
                
                # Get embedding dimension
                embedding_dim = len(embedding)
                logger.info(f"Search vector dimension: {embedding_dim}")
                
                # Convert the embedding to a string for PostgreSQL
                embedding_str = '[' + ','.join(map(str, embedding)) + ']'
                
                # Skip dimension check which is causing issues
                # Instead use direct pgvector operation which handles dimension matching
                
                # Simple direct query that's more resilient
                query = text("""
                    SELECT movie_id
                    FROM movies
                    WHERE description_embedding IS NOT NULL
                    AND movie_id NOT IN :exclude_ids
                    ORDER BY description_embedding <=> cast(:embedding as vector)
                    LIMIT :limit
                """)
                
                result = fresh_db.execute(
                    query, 
                    {
                        'exclude_ids': exclude_tuple,
                        'embedding': embedding_str,
                        'limit': limit
                    }
                )
                
                # Get movie IDs from result
                movie_ids = [row[0] for row in result]
                
                if movie_ids:
                    # Get full movie objects
                    movies = fresh_db.query(Movie).filter(Movie.movie_id.in_(movie_ids)).all()
                    # Sort by the original order from vector search
                    sorted_movies = sorted(movies, key=lambda m: movie_ids.index(m.movie_id))
                    return sorted_movies
                    
                # If no results found, continue to fallback
                logger.info("Vector search found no results, using fallback")
        
            except Exception as e:
                # Always rollback on error
                fresh_db.rollback()
                logger.error(f"Vector search failed, falling back to genre-based search: {str(e)[:200]}")
        else:
            logger.info("pgvector not available, using fallback search")
        
        # Fallback search with fresh transaction
        movies = fresh_db.query(Movie).filter(
            ~Movie.movie_id.in_(exclude_tuple)
        ).order_by(desc(Movie.rating)).limit(limit).all()
        return movies
            
    except Exception as e:
        # Ensure rollback
        fresh_db.rollback()
        logger.error(f"Error in fallback search: {e}")
        return []
        
    finally:
        # Always close the session
        fresh_db.close()

def search_by_embedding(db: Session, query_text: str, limit: int = 20) -> List[Movie]:
    """
    Search for movies by generating an embedding for the query text and finding similar movies.
    """
    # Create a fresh session to avoid transaction conflicts
    from ..database.connection import SessionLocal
    fresh_db = SessionLocal()
    
    try:
        # Generate embedding for query
        query_embedding = get_embedding(query_text)
        
        # Find similar movies using the fresh session
        return find_similar_movies(fresh_db, query_embedding, limit)
        
    except Exception as e:
        # Ensure rollback
        fresh_db.rollback()
        logger.error(f"Error searching by embedding: {e}")
        # Return empty list instead of falling back to text search
        # which will be handled by the calling function
        return []
    finally:
        # Always close the fresh session
        fresh_db.close()

def _text_search_fallback(db: Session, query_text: str, limit: int = 20) -> List[Movie]:
    """Text search fallback when embedding search fails"""
    try:
        with db.begin():
            search_query = f"%{query_text}%"
            return db.query(Movie).filter(
                Movie.title.ilike(search_query) | 
                Movie.description.ilike(search_query)
            ).order_by(desc(Movie.rating)).limit(limit).all()
    except Exception as e:
        db.rollback()
        logger.error(f"Text search fallback also failed: {e}")
        
        # Last resort - return some popular movies
        try:
            with db.begin():
                return db.query(Movie).order_by(desc(Movie.rating)).limit(limit).all()
        except Exception as e2:
            db.rollback()
            logger.error(f"Last resort fallback also failed: {e2}")
            return []
