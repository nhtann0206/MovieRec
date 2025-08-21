import os
import json
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
import time
import sys
import shutil
import datetime
from sqlalchemy.orm import Session

# Add project root to path so we can import backend modules
sys.path.append(str(Path(__file__).resolve().parent.parent))

from backend.config.settings import settings
from backend.database.models import Movie, Genre, Actor
from backend.embeddings.vector_store import store_movie_embedding

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Add the missing functions
def ensure_directory(directory_path: str) -> bool:
    """Ensure a directory exists, create it if necessary"""
    try:
        os.makedirs(directory_path, exist_ok=True)
        return True
    except Exception as e:
        logger.error(f"Error creating directory {directory_path}: {e}")
        return False

def save_json(data: Any, file_path: str) -> bool:
    """Save data as JSON to file"""
    try:
        # Ensure directory exists
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Data saved to {file_path}")
        return True
    except Exception as e:
        logger.error(f"Error saving data to {file_path}: {e}")
        return False

def load_json(file_path: str) -> Any:
    """Load data from JSON file"""
    try:
        if not os.path.exists(file_path):
            logger.warning(f"File not found: {file_path}")
            return None
            
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        logger.info(f"Data loaded from {file_path}")
        return data
    except Exception as e:
        logger.error(f"Error loading data from {file_path}: {e}")
        return None

def create_backup(source_file: str, backup_dir: str = None) -> bool:
    """Create a backup of a file"""
    if not os.path.exists(source_file):
        logger.warning(f"Source file not found: {source_file}")
        return False
        
    if backup_dir is None:
        backup_dir = os.path.join(os.path.dirname(source_file), "backups")
        
    # Ensure backup directory exists
    ensure_directory(backup_dir)
    
    # Create backup filename with timestamp
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = os.path.basename(source_file)
    backup_filename = f"{os.path.splitext(filename)[0]}_{timestamp}{os.path.splitext(filename)[1]}"
    backup_path = os.path.join(backup_dir, backup_filename)
    
    try:
        # Load source data
        data = load_json(source_file)
        if data is None:
            return False
            
        # Save to backup location
        return save_json(data, backup_path)
    except Exception as e:
        logger.error(f"Error creating backup: {e}")
        return False

def merge_movie_data(movie_file: str, trailer_file: str, output_file: str = None) -> List[Dict]:
    """
    Merge movie data from TMDb with trailer data from YouTube.
    
    Args:
        movie_file: Path to the TMDb movie data JSON file
        trailer_file: Path to the YouTube trailer data JSON file
        output_file: Path to save the merged data (if provided)
        
    Returns:
        List of merged movie data dictionaries
    """
    try:
        # Load movie data
        with open(movie_file, 'r', encoding='utf-8') as f:
            movies = json.load(f)
        
        # Load trailer data
        with open(trailer_file, 'r', encoding='utf-8') as f:
            trailer_data = json.load(f)
        
        # Create lookup dictionary for trailers
        trailer_lookup = {m.get("tmdb_id"): m.get("trailer_youtube_id") for m in trailer_data if m.get("tmdb_id")}
        
        # Merge data
        for movie in movies:
            tmdb_id = movie.get("tmdb_id")
            if tmdb_id in trailer_lookup:
                movie["trailer_youtube_id"] = trailer_lookup[tmdb_id]
        
        # Save merged data if output file provided
        if output_file:
            os.makedirs(os.path.dirname(os.path.abspath(output_file)), exist_ok=True)
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(movies, f, ensure_ascii=False, indent=2)
            logger.info(f"Saved merged movie data to {output_file}")
        
        return movies
    
    except Exception as e:
        logger.error(f"Error merging movie data: {e}")
        return []

def import_movies_to_db(movies: List[Dict], db: Session) -> int:
    """
    Import movie data into the database.
    
    Args:
        movies: List of movie data dictionaries
        db: SQLAlchemy database session
        
    Returns:
        Number of movies successfully imported
    """
    imported_count = 0
    skipped_count = 0
    error_count = 0
    
    # Create genre lookup dictionary to avoid duplicates
    genres = {}
    
    # Create actor lookup dictionary to avoid duplicates
    actors = {}
    
    for movie_data in movies:
        try:
            # Check if movie already exists
            existing = db.query(Movie).filter(Movie.tmdb_id == movie_data.get("tmdb_id")).first()
            if existing:
                logger.info(f"Movie already exists: {movie_data.get('title')}")
                skipped_count += 1
                continue
            
            # Create movie object
            movie = Movie(
                tmdb_id=movie_data.get("tmdb_id"),
                title=movie_data.get("title"),
                description=movie_data.get("description"),
                poster_url=movie_data.get("poster_url"),
                trailer_youtube_id=movie_data.get("trailer_youtube_id"),
                release_year=movie_data.get("release_year"),
                rating=movie_data.get("rating"),
                director=movie_data.get("director")
            )
            
            # Add genres
            for genre_name in movie_data.get("genres", []):
                if genre_name not in genres:
                    # Check if genre already exists in database
                    genre = db.query(Genre).filter(Genre.name == genre_name).first()
                    if not genre:
                        genre = Genre(name=genre_name)
                        db.add(genre)
                    genres[genre_name] = genre
                
                movie.genres.append(genres[genre_name])
            
            # Add actors
            for actor_name in movie_data.get("actors", []):
                if actor_name not in actors:
                    # Check if actor already exists in database
                    actor = db.query(Actor).filter(Actor.name == actor_name).first()
                    if not actor:
                        actor = Actor(name=actor_name)
                        db.add(actor)
                    actors[actor_name] = actor
                
                movie.actors.append(actors[actor_name])
            
            # Add movie to database
            db.add(movie)
            db.commit()
            
            # Generate and store embedding for the movie
            store_movie_embedding(db, movie.movie_id)
            
            logger.info(f"Imported movie: {movie.title}")
            imported_count += 1
            
            # Commit every 10 movies to avoid long transactions
            if imported_count % 10 == 0:
                logger.info(f"Progress: {imported_count} movies imported")
                
        except Exception as e:
            error_count += 1
            logger.error(f"Error importing movie '{movie_data.get('title')}': {e}")
            db.rollback()
    
    logger.info(f"Import summary: {imported_count} imported, {skipped_count} skipped, {error_count} errors")
    return imported_count

def backup_data_files():
    """
    Backup data files before starting a new crawl.
    """
    data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
    raw_dir = os.path.join(data_dir, "raw")
    backup_dir = os.path.join(data_dir, "backups", datetime.datetime.now().strftime("%Y%m%d_%H%M%S"))
    
    if os.path.exists(raw_dir):
        try:
            os.makedirs(backup_dir, exist_ok=True)
            shutil.copytree(raw_dir, os.path.join(backup_dir, "raw"))
            logger.info(f"Backed up raw data to {backup_dir}")
        except Exception as e:
            logger.error(f"Error backing up data: {e}")

def main():
    # Define data directory paths
    data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
    raw_dir = os.path.join(data_dir, "raw")
    processed_dir = os.path.join(data_dir, "processed")
    
    # Ensure directories exist
    os.makedirs(os.path.join(raw_dir, "movies"), exist_ok=True)
    os.makedirs(os.path.join(raw_dir, "trailers"), exist_ok=True)
    os.makedirs(processed_dir, exist_ok=True)
    
    # Define file paths
    movies_file = os.path.join(raw_dir, "movies", "tmdb_movies.json")
    trailers_file = os.path.join(raw_dir, "trailers", "movie_trailers.json")
    merged_file = os.path.join(processed_dir, "movies.json")
    
    # Check if required files exist
    if not os.path.exists(movies_file) or not os.path.exists(trailers_file):
        logger.error("Required files not found")
        logger.info("Please run tmdb_crawler.py and youtube_crawler.py first")
        return
    
    # Merge movie data
    merge_movie_data(movies_file, trailers_file, output_file=merged_file)

if __name__ == "__main__":
    main()
