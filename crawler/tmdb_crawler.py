import requests
import logging
import json
import time
from typing import List, Dict, Any, Optional
import os
import sys
from pathlib import Path

# Add project root to path so we can import backend modules
sys.path.append(str(Path(__file__).resolve().parent.parent))

from backend.config.settings import settings
from backend.utils.helpers import parse_year_from_date, clean_text

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

class TMDbCrawler:
    """
    Crawler for The Movie Database (TMDb) API.
    Fetches movie metadata for storage in the recommendation system.
    """
    
    BASE_URL = "https://api.themoviedb.org/3"
    IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w500"
    
    def __init__(self, api_key: str = None):
        """
        Initialize the TMDb crawler.
        
        Args:
            api_key: TMDb API key (if None, uses from settings)
        """
        self.api_key = api_key or settings.TMDB_API_KEY
        if not self.api_key:
            raise ValueError("TMDb API key is required. Set it in .env or pass to constructor.")
    
    def get_popular_movies(self, page: int = 1, language: str = "en-US") -> List[Dict]:
        """
        Get popular movies from TMDb.
        
        Args:
            page: Page number for results (1-1000)
            language: Language for results (e.g., 'en-US', 'vi-VN')
            
        Returns:
            List of movie data dictionaries
        """
        endpoint = f"{self.BASE_URL}/movie/popular"
        params = {
            "api_key": self.api_key,
            "language": language,
            "page": page,
            "include_adult": False 
        }
        
        try:
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            data = response.json()
            return data.get("results", [])
        except Exception as e:
            logger.error(f"Error fetching popular movies: {e}")
            return []
    
    def get_top_rated_movies(self, page: int = 1, language: str = "en-US") -> List[Dict]:
        """
        Get top rated movies from TMDb.
        
        Args:
            page: Page number for results (1-1000)
            language: Language for results (e.g., 'en-US', 'vi-VN')
            
        Returns:
            List of movie data dictionaries
        """
        endpoint = f"{self.BASE_URL}/movie/top_rated"
        params = {
            "api_key": self.api_key,
            "language": language,
            "page": page,
            "include_adult": False  # Exclude adult content
        }
        
        try:
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            data = response.json()
            return data.get("results", [])
        except Exception as e:
            logger.error(f"Error fetching top rated movies: {e}")
            return []
    
    def get_movies_by_genre(self, genre_id: int, page: int = 1, language: str = "en-US") -> List[Dict]:
        """
        Get movies by genre from TMDb.
        
        Args:
            genre_id: TMDb genre ID
            page: Page number for results (1-1000)
            language: Language for results (e.g., 'en-US', 'vi-VN')
            
        Returns:
            List of movie data dictionaries
        """
        endpoint = f"{self.BASE_URL}/discover/movie"
        params = {
            "api_key": self.api_key,
            "language": language,
            "page": page,
            "with_genres": genre_id,
            "sort_by": "popularity.desc",
            "include_adult": False  # Exclude adult content
        }
        
        try:
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            data = response.json()
            return data.get("results", [])
        except Exception as e:
            logger.error(f"Error fetching movies by genre {genre_id}: {e}")
            return []
    
    def get_movie_details(self, movie_id: int, language: str = "en-US") -> Optional[Dict]:
        """
        Get detailed information for a specific movie.
        
        Args:
            movie_id: TMDb movie ID
            language: Language for results (e.g., 'en-US', 'vi-VN')
            
        Returns:
            Movie details dictionary or None if error
        """
        endpoint = f"{self.BASE_URL}/movie/{movie_id}"
        params = {
            "api_key": self.api_key,
            "language": language,
            "append_to_response": "credits,videos,images"  
        }
        
        try:
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            logger.error(f"Error fetching movie details for ID {movie_id}: {e}")
            return None
    
    def get_movie_genres(self, language: str = "en-US") -> List[Dict]:
        """
        Get list of movie genres from TMDb.
        
        Args:
            language: Language for results (e.g., 'en-US', 'vi-VN')
            
        Returns:
            List of genre dictionaries (id, name)
        """
        endpoint = f"{self.BASE_URL}/genre/movie/list"
        params = {
            "api_key": self.api_key,
            "language": language
        }
        
        try:
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            data = response.json()
            return data.get("genres", [])
        except Exception as e:
            logger.error(f"Error fetching movie genres: {e}")
            return []
    
    def search_movies(self, query: str, page: int = 1, language: str = "en-US") -> List[Dict]:
        """
        Search for movies by title.
        
        Args:
            query: Search query string
            page: Page number for results
            language: Language for results (e.g., 'en-US', 'vi-VN')
            
        Returns:
            List of movie results
        """
        endpoint = f"{self.BASE_URL}/search/movie"
        params = {
            "api_key": self.api_key,
            "language": language,
            "query": query,
            "page": page,
            "include_adult": False  # Exclude adult content
        }
        
        try:
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            data = response.json()
            return data.get("results", [])
        except Exception as e:
            logger.error(f"Error searching for movies with query '{query}': {e}")
            return []
    
    def get_movie_videos(self, movie_id: int, language: str = "en-US") -> List[Dict]:
        """
        Get videos (trailers, teasers, etc.) for a specific movie directly from TMDb.
        
        Args:
            movie_id: TMDb movie ID
            language: Language for results (e.g., 'en-US', 'vi-VN')
            
        Returns:
            List of video data dictionaries
        """
        endpoint = f"{self.BASE_URL}/movie/{movie_id}/videos"
        params = {
            "api_key": self.api_key,
            "language": language
        }
        
        try:
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            data = response.json()
            return data.get("results", [])
        except Exception as e:
            logger.error(f"Error fetching videos for movie ID {movie_id}: {e}")
            return []
    
    def get_movie_trailer(self, movie_id: int, language: str = "en-US") -> Optional[str]:
        """
        Get the YouTube trailer ID for a movie directly from TMDb.
        
        Args:
            movie_id: TMDb movie ID
            language: Language for results (e.g., 'en-US', 'vi-VN')
            
        Returns:
            YouTube video ID or None if not found
        """
        try:
            videos = self.get_movie_videos(movie_id, language)
            
            # Filter videos to get trailers from YouTube
            youtube_trailers = [
                video for video in videos 
                if video.get("site") == "YouTube" and video.get("type") == "Trailer"
            ]
            
            # If no YouTube trailers, look for teasers
            if not youtube_trailers:
                youtube_trailers = [
                    video for video in videos 
                    if video.get("site") == "YouTube" and video.get("type") == "Teaser"
                ]
                
            # If still nothing, look for any YouTube video
            if not youtube_trailers:
                youtube_trailers = [
                    video for video in videos 
                    if video.get("site") == "YouTube"
                ]
            
            # Return the key of the first match, or None if none found
            if youtube_trailers:
                logger.info(f"Found YouTube trailer for movie ID {movie_id}: {youtube_trailers[0].get('name')}")
                return youtube_trailers[0].get("key")
            else:
                logger.warning(f"No YouTube trailer found for movie ID {movie_id}")
                return None
                
        except Exception as e:
            logger.error(f"Error getting trailer for movie ID {movie_id}: {e}")
            return None
    
    def process_movie_data(self, movie: Dict) -> Optional[Dict]:
        """
        Process movie data into the format needed for the database.
        Returns None for movies that should be filtered out.
        
        Args:
            movie: Movie data dictionary from TMDb API
            
        Returns:
            Processed movie data or None if the movie should be skipped
        """
        # Skip movies without a title or with "Adult" flag
        if not movie.get("title") or movie.get("adult") == True:
            logger.info(f"Skipping movie: Missing title or marked as adult content")
            return None
            
        # Get additional details
        movie_id = movie.get("id")
        details = self.get_movie_details(movie_id) if movie_id else None
        
        # Extract genre names
        genre_ids = movie.get("genre_ids", [])
        genres = []
        if details and "genres" in details:
            genres = [genre.get("name") for genre in details.get("genres", [])]
        
        # Skip adult content - double check with details
        if movie.get("adult") or (details and details.get("adult")):
            logger.info(f"Skipping adult content: {movie.get('title')}")
            return None
        
        # Skip very old movies (before 1980) unless they have high ratings
        release_year = parse_year_from_date(movie.get("release_date"))
        if release_year and release_year < 1980 and movie.get("vote_average", 0) < 7.5:
            logger.info(f"Skipping old movie with low rating: {movie.get('title')} ({release_year})")
            return None
        
        # Skip movies with potentially inappropriate titles
        inappropriate_keywords = ["sex", "porn", "xxx", "adult", "erotic"]
        if any(keyword in movie.get("title", "").lower() for keyword in inappropriate_keywords):
            logger.info(f"Skipping movie with potentially inappropriate title: {movie.get('title')}")
            return None

        # Extract director and actors
        director = None
        actors = []
        
        if details and "credits" in details:
            # Find director
            directors = [crew for crew in details["credits"].get("crew", []) if crew.get("job") == "Director"]
            if directors:
                director = directors[0].get("name")
            
            # Get top actors
            cast = details["credits"].get("cast", [])
            actors = [person.get("name") for person in cast[:10]]  # Get top 10 actors
        
        # Get trailer directly from TMDb
        trailer_id = self.get_movie_trailer(movie_id) if movie_id else None
        
        # Format data for database
        processed_data = {
            "movie_id": movie_id,
            "tmdb_id": movie_id,
            "title": movie.get("title", "Unknown Title"),
            "description": clean_text(movie.get("overview", "")),
            "genres": genres,
            "poster_url": f"{self.IMAGE_BASE_URL}{movie.get('poster_path')}" if movie.get("poster_path") else None,
            "trailer_youtube_id": trailer_id,
            "release_year": release_year,
            "rating": movie.get("vote_average", 0.0),
            "actors": actors,
            "director": director
        }
        
        return processed_data
    
    def crawl_movies(self, count: int = 100, save_path: str = None) -> List[Dict]:
        """
        Crawl multiple movies and process the data.
        
        Args:
            count: Number of movies to crawl
            save_path: Path to save the results as JSON (if provided)
            
        Returns:
            List of processed movie data
        """
        movies = []
        skipped_count = 0
        filtered_count = 0
        pages_needed = (count // 20) + (1 if count % 20 > 0 else 0)  # TMDb returns 20 results per page
        
        logger.info(f"Crawling {count} movies from TMDb (approximately {pages_needed} pages)...")
        
        # First get popular movies
        page = 1
        max_pages = 20  # Limit to 20 pages to avoid excessive API calls
        
        while len(movies) < count and page <= max_pages:
            logger.info(f"Fetching popular movies page {page}...")
            batch = self.get_popular_movies(page=page)
            if not batch:
                break
                
            for movie_data in batch:
                try:
                    # Skip if already processed
                    if any(m["tmdb_id"] == movie_data.get("id") for m in movies):
                        skipped_count += 1
                        continue
                        
                    processed_movie = self.process_movie_data(movie_data)
                    
                    # Skip if movie was filtered out
                    if not processed_movie:
                        filtered_count += 1
                        continue
                        
                    movies.append(processed_movie)
                    logger.info(f"Processed movie: {processed_movie['title']} ({processed_movie['release_year']})")
                    
                    # Rate limiting
                    time.sleep(0.25)  # Avoid hitting TMDb rate limits
                    
                    # Break if we have enough movies
                    if len(movies) >= count:
                        break
                        
                except Exception as e:
                    logger.error(f"Error processing movie: {e}")
            
            page += 1
        
        # If we still need more movies, get top-rated as well
        if len(movies) < count:
            logger.info(f"Not enough movies from popular list. Getting top-rated movies...")
            page = 1
            while len(movies) < count and page <= max_pages:
                logger.info(f"Fetching top-rated movies page {page}...")
                batch = self.get_top_rated_movies(page=page)
                if not batch:
                    break
                    
                for movie_data in batch:
                    try:
                        # Skip duplicates
                        if any(m["tmdb_id"] == movie_data.get("id") for m in movies):
                            skipped_count += 1
                            continue
                            
                        processed_movie = self.process_movie_data(movie_data)
                        
                        # Skip if movie was filtered out
                        if not processed_movie:
                            filtered_count += 1
                            continue
                            
                        movies.append(processed_movie)
                        logger.info(f"Processed movie: {processed_movie['title']} ({processed_movie['release_year']})")
                        
                        # Rate limiting
                        time.sleep(0.25)
                        
                        # Break if we have enough movies
                        if len(movies) >= count:
                            break
                            
                    except Exception as e:
                        logger.error(f"Error processing movie: {e}")
                
                page += 1
        
        logger.info(f"Crawling summary: {len(movies)} movies processed, {filtered_count} filtered out, {skipped_count} skipped as duplicates")
        
        # Save results if path provided
        if save_path:
            os.makedirs(os.path.dirname(os.path.abspath(save_path)), exist_ok=True)
            with open(save_path, 'w', encoding='utf-8') as f:
                json.dump(movies, f, ensure_ascii=False, indent=2)
            logger.info(f"Saved {len(movies)} movies to {save_path}")
        
        return movies[:count]  # Ensure we don't return more than requested

def main():
    # Get data directory
    data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
    raw_dir = os.path.join(data_dir, "raw", "movies")
    os.makedirs(raw_dir, exist_ok=True)
    
    # Create output file path
    output_file = os.path.join(raw_dir, "tmdb_movies.json")
    
    # Create crawler and crawl movies
    crawler = TMDbCrawler()
    crawler.crawl_movies(count=100, save_path=output_file)

if __name__ == "__main__":
    main()

# Add this standalone function at the end of the file
def crawl_movies(api_key: str = None, count: int = 100) -> List[Dict]:
    """
    Standalone function to crawl movies from TMDb API.
    
    Args:
        api_key: TMDb API key (if None, uses from settings)
        count: Number of movies to crawl
        
    Returns:
        List of processed movie data dictionaries
    """
    crawler = TMDbCrawler(api_key=api_key)
    return crawler.crawl_movies(count=count)
