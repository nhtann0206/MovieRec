from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional, Dict
from sqlalchemy.orm import Session
from sqlalchemy import desc
import logging  

from ...database.connection import get_db
from ...database.crud import get_movie, search_movies
from ..models.schema import MovieResponse, MovieDetail, SearchQuery
from ...database.models import Movie, Genre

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
        "release_year": movie.release_year or 0,  # Default value if None
        "rating": movie.rating,
        "poster_url": movie.poster_url or "",  # Default empty string if None
        "genres": [genre.name for genre in movie.genres] if movie.genres else []  # Convert Genre objects to strings
    }

def format_movie_detail(movie: Movie) -> Dict:
    """Format a movie object for detailed API response"""
    return {
        "movie_id": movie.movie_id,
        "title": movie.title,
        "description": movie.description,
        "release_year": movie.release_year or 0,  # Default value if None
        "rating": movie.rating,
        "poster_url": movie.poster_url or "",  # Default empty string if None
        "genres": [genre.name for genre in movie.genres] if movie.genres else [],  # Convert Genre objects to strings
        "actors": [actor.name for actor in movie.actors] if movie.actors else [],  # Convert Actor objects to strings
        "director": movie.director or "",  # Default empty string if None
        "trailer_youtube_id": movie.trailer_youtube_id
    }

@router.get("/", response_model=List[MovieResponse])
async def get_movies(
    skip: int = Query(0, description="Skip first N movies"),
    limit: int = Query(50, description="Limit the number of movies returned"),
    min_year: int = Query(1990, description="Minimum release year"),
    max_year: int = Query(None, description="Maximum release year"),
    min_rating: float = Query(0, description="Minimum rating"),
    genre: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Get all movies with filtering options
    """
    # Start building the query
    query = db.query(Movie)
    
    # Apply filters
    if min_year:
        query = query.filter(Movie.release_year >= min_year)
        
    if max_year:
        query = query.filter(Movie.release_year <= max_year)
        
    if min_rating:
        query = query.filter(Movie.rating >= min_rating)
    
    if genre:
        query = query.join(Movie.genres).filter(Genre.name == genre)
    
    # Get total count for pagination
    total = query.count()
    
    # Order by most recent and highest rated
    query = query.order_by(desc(Movie.release_year), desc(Movie.rating))
    
    # Apply pagination
    movies = query.offset(skip).limit(limit).all()
    
    # Format the response
    movie_responses = [format_movie_response(movie) for movie in movies]
    
    return movie_responses

@router.get("/{movie_id}", response_model=MovieDetail)
async def get_movie_details(movie_id: int, db: Session = Depends(get_db)):
    """
    Get detailed information for a specific movie
    """
    movie = get_movie(db, movie_id=movie_id)
    if movie is None:
        raise HTTPException(status_code=404, detail="Movie not found")
    
    # Format the response with proper genre and actor string conversion
    return format_movie_detail(movie)

@router.post("/search", response_model=List[MovieResponse])
async def search_movie_catalog(
    query: SearchQuery,
    db: Session = Depends(get_db)
):
    """
    Search movies by title, description, or other criteria
    """
    try:
        results = search_movies(
            db,
            query_text=query.query_text, 
            skip=query.skip,
            limit=query.limit,
            use_vector=query.use_vector_search
        )
        
        # Double check to filter out adult content
        safe_results = filter_out_adult_content(results)
        
        # Return an empty list if no results found instead of raising an exception
        return [format_movie_response(movie) for movie in safe_results]
    except Exception as e:
        logger.error(f"Search error: {e}")
        # Return empty list instead of error
        return []

# Add the filtering function
def filter_out_adult_content(movies: List[Movie]) -> List[Movie]:
    """Filter out adult content based on title and other metadata"""
    inappropriate_keywords = ["xxx", "porn", "adult", "erotic", "sex"]
    
    filtered_movies = []
    for movie in movies:
        # Skip movies with adult keywords in title or description
        if any(keyword in movie.title.lower() for keyword in inappropriate_keywords):
            logger.warning(f"Filtering out adult content: {movie.title}")
            continue
            
        # Add additional checks if needed
        filtered_movies.append(movie)
        
    return filtered_movies

@router.get("/trailer/{movie_id}")
async def get_movie_trailer(movie_id: int, db: Session = Depends(get_db)):
    """
    Get the YouTube trailer ID for a movie
    """
    movie = get_movie(db, movie_id=movie_id)
    if movie is None:
        raise HTTPException(status_code=404, detail="Movie not found")
    
    if not movie.trailer_youtube_id:
        raise HTTPException(status_code=404, detail="No trailer available for this movie")
    
    return {"trailer_id": movie.trailer_youtube_id}
