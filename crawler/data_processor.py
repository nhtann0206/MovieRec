import os
import sys
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
import sqlalchemy

# Add project root to path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from backend.database.connection import SessionLocal
from backend.database.models import Movie, Genre, Actor
from backend.embeddings.embedder import get_movie_embedding

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def process_movie_data(movie_data: List[Dict[str, Any]], create_embeddings: bool = True) -> List[Dict[str, Any]]:
    """Process and validate movie data"""
    processed_movies = []
    
    for movie in movie_data:
        # Validate required fields
        if not movie.get("title") or not movie.get("description"):
            logger.warning(f"Skipping movie with missing title or description: {movie}")
            continue
        
        processed_movie = {
            "tmdb_id": movie.get("tmdb_id"),
            "title": movie.get("title"),
            "description": movie.get("description"),
            "release_year": movie.get("release_year"),
            "rating": movie.get("rating", 0.0),
            "poster_url": movie.get("poster_url", ""),
            "trailer_youtube_id": movie.get("trailer_youtube_id"),
            "director": movie.get("director", ""),
            "genres": movie.get("genres", []),
            "actors": movie.get("actors", []),
        }
        
        # Create embedding if requested
        if create_embeddings:
            try:
                embedding = get_movie_embedding(movie["title"], movie["description"])
                
                # Always ensure the embedding has 1536 dimensions
                if len(embedding) != 1536:
                    logger.warning(f"Embedding dimension mismatch for '{movie['title']}': got {len(embedding)}, expecting 1536")
                    
                    # Force correct dimension
                    if len(embedding) < 1536:
                        embedding = embedding + [0.0] * (1536 - len(embedding))
                    else:
                        embedding = embedding[:1536]
                        
                    logger.info(f"Fixed embedding dimensions for '{movie['title']}': now {len(embedding)}")
                
                processed_movie["description_embedding"] = embedding
                
            except Exception as e:
                logger.warning(f"Error creating embedding for movie '{movie['title']}', using zero vector: {e}")
                # Always use a vector of the correct dimension
                processed_movie["description_embedding"] = [0.0] * 1536
        
        processed_movies.append(processed_movie)
    
    return processed_movies

def import_to_database(movies: List[Dict[str, Any]]) -> bool:
    """Import processed movie data into the database"""
    db = SessionLocal()
    
    try:
        # Track import stats
        imported_count = 0
        updated_count = 0
        error_count = 0
        
        # Pre-fetch all existing genres to avoid unique constraint violations
        existing_genres = {genre.name: genre for genre in db.query(Genre).all()}
        
        # Pre-fetch all existing actors to avoid duplicates
        existing_actors = {actor.name: actor for actor in db.query(Actor).all()}

        # Get existing movie IDs by TMDB ID for efficient lookup
        existing_tmdb_ids = {}
        for row in db.query(Movie.movie_id, Movie.tmdb_id).filter(Movie.tmdb_id.isnot(None)).all():
            movie_id, tmdb_id = row
            existing_tmdb_ids[tmdb_id] = movie_id
        
        # Track which movies were processed to handle deletions if needed
        processed_ids = set()
        
        for movie_data in movies:
            try:
                # Check if movie already exists by TMDb ID
                existing_movie = None
                tmdb_id = movie_data.get("tmdb_id")
                
                if tmdb_id and tmdb_id in existing_tmdb_ids:
                    existing_movie = db.query(Movie).filter(Movie.movie_id == existing_tmdb_ids[tmdb_id]).first()
                    if existing_movie:
                        processed_ids.add(existing_movie.movie_id)
                
                if not existing_movie:
                    # Create new movie
                    new_movie = Movie(
                        tmdb_id=movie_data.get("tmdb_id"),
                        title=movie_data["title"],
                        description=movie_data["description"],
                        release_year=movie_data.get("release_year"),
                        rating=movie_data["rating"],
                        poster_url=movie_data.get("poster_url"),
                        trailer_youtube_id=movie_data.get("trailer_youtube_id"),
                        director=movie_data.get("director"),
                        description_embedding=movie_data.get("description_embedding"),
                    )
                    
                    # Add movie to session first
                    db.add(new_movie)
                    db.flush() 
                    
                    # Store ID for tracking processed movies
                    processed_ids.add(new_movie.movie_id)
                    
                    # Add genres - use the existing ones or create new ones
                    movie_genres = []
                    for genre_name in set(movie_data.get("genres", [])):  
                        if genre_name in existing_genres:
                            genre = existing_genres[genre_name]
                        else:
                            # Check if genre exists in DB
                            genre = db.query(Genre).filter(Genre.name == genre_name).first()
                            if not genre:
                                # Create new genre
                                genre = Genre(name=genre_name)
                                db.add(genre)
                                db.flush()
                                existing_genres[genre_name] = genre
                        
                        movie_genres.append(genre)
                    
                    # Add actors - use existing ones or create new ones
                    movie_actors = []
                    for actor_name in set(movie_data.get("actors", [])):  # Use set to avoid duplicates
                        if actor_name in existing_actors:
                            actor = existing_actors[actor_name]
                        else:
                            # Check if actor exists in DB
                            actor = db.query(Actor).filter(Actor.name == actor_name).first()
                            if not actor:
                                # Create new actor
                                actor = Actor(name=actor_name)
                                db.add(actor)
                                db.flush()
                                existing_actors[actor_name] = actor
                        
                        movie_actors.append(actor)
                    
                    # Now that all objects are in session, establish relationships
                    for genre in movie_genres:
                        new_movie.genres.append(genre)
                    
                    for actor in movie_actors:
                        new_movie.actors.append(actor)
                    
                    # Final commit will be done later
                    imported_count += 1
                    
                else:
                    # Update existing movie properties
                    existing_movie.title = movie_data["title"]
                    existing_movie.description = movie_data["description"]
                    existing_movie.release_year = movie_data.get("release_year")
                    existing_movie.rating = movie_data["rating"]
                    existing_movie.poster_url = movie_data.get("poster_url")
                    existing_movie.trailer_youtube_id = movie_data.get("trailer_youtube_id")
                    existing_movie.director = movie_data.get("director")
                    
                    if movie_data.get("description_embedding"):
                        existing_movie.description_embedding = movie_data["description_embedding"]
                    
                    # Update genres - first get existing genre names
                    existing_genre_names = {genre.name for genre in existing_movie.genres}
                    
                    # Add any new genres
                    for genre_name in set(movie_data.get("genres", [])):
                        if genre_name not in existing_genre_names:
                            if genre_name in existing_genres:
                                genre = existing_genres[genre_name]
                            else:
                                genre = db.query(Genre).filter(Genre.name == genre_name).first()
                                if not genre:
                                    genre = Genre(name=genre_name)
                                    db.add(genre)
                                    db.flush()
                                    existing_genres[genre_name] = genre
                            
                            existing_movie.genres.append(genre)
                    
                    # Update actors - first get existing actor names
                    existing_actor_names = {actor.name for actor in existing_movie.actors}
                    
                    # Add any new actors
                    for actor_name in set(movie_data.get("actors", [])):
                        if actor_name not in existing_actor_names:
                            if actor_name in existing_actors:
                                actor = existing_actors[actor_name]
                            else:
                                actor = db.query(Actor).filter(Actor.name == actor_name).first()
                                if not actor:
                                    actor = Actor(name=actor_name)
                                    db.add(actor)
                                    db.flush()
                                    existing_actors[actor_name] = actor
                            
                            existing_movie.actors.append(actor)
                    
                    # Updated count will be used for reporting
                    updated_count += 1
                
            except sqlalchemy.exc.IntegrityError as e:
                db.rollback()
                error_count += 1
                logger.error(f"Integrity error processing movie '{movie_data.get('title')}': {e}")
            except Exception as e:
                db.rollback()
                error_count += 1
                logger.error(f"Error processing movie '{movie_data.get('title')}': {e}")
        
        # Final commit for all movies
        db.commit()
        logger.info(f"Import summary: {imported_count} imported, {updated_count} updated, {error_count} errors")
        return True
        
    except Exception as e:
        logger.error(f"Database import failed: {e}")
        db.rollback()
        return False
        
    finally:
        db.close()

def process_and_import_movies(movie_data: List[Dict[str, Any]], create_embeddings: bool = True) -> bool:
    """Process movie data and import to database"""
    logger.info(f"Processing {len(movie_data)} movies...")
    
    # Process movie data
    processed_movies = process_movie_data(movie_data, create_embeddings)
    
    # Import to database
    return import_to_database(processed_movies)
