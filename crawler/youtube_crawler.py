"""
DEPRECATED: This module uses the YouTube API directly and may hit quota limits.
The TMDb crawler now gets trailer information directly from TMDb's API.
This file is kept for reference only.
"""
import requests
import logging
import json
import time
import random
from typing import List, Dict, Any, Optional
import os
import sys
from pathlib import Path

# Add project root to path so we can import backend modules
sys.path.append(str(Path(__file__).resolve().parent.parent))

from backend.config.settings import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

class YouTubeCrawler:
    """
    Crawler for YouTube API with improved rate limiting handling.
    Searches for movie trailers and fetches video information.
    """
    
    BASE_URL = "https://www.googleapis.com/youtube/v3"
    
    def __init__(self, api_key: str = None):
        """
        Initialize the YouTube crawler.
        
        Args:
            api_key: YouTube API key (if None, uses from settings)
        """
        self.api_key = api_key or settings.YOUTUBE_API_KEY
        if not self.api_key:
            raise ValueError("YouTube API key is required. Set it in .env or pass to constructor.")
        
        # Enhanced rate limiting parameters
        self.max_retries = 5  # Increased from 3
        self.base_delay = 5  # Increased from 2
        self.quota_reset_wait = 60  # Wait 60 seconds if quota is exhausted
        self.quota_error_count = 0
        self.max_quota_errors = 3  # After this many consecutive errors, assume quota is exhausted
    
    def search_video(self, query: str, max_results: int = 1) -> List[Dict]:
        """
        Search for videos on YouTube with enhanced retry logic for rate limiting.
        
        Args:
            query: Search query string
            max_results: Maximum number of results to return
            
        Returns:
            List of video data dictionaries
        """
        endpoint = f"{self.BASE_URL}/search"
        params = {
            "key": self.api_key,
            "q": query,
            "part": "snippet",
            "type": "video",
            "maxResults": max_results,
            "videoEmbeddable": "true"
        }
        
        # If we've had multiple quota errors in a row, take a longer break
        if self.quota_error_count >= self.max_quota_errors:
            logger.warning(f"YouTube API quota appears to be exhausted. Waiting {self.quota_reset_wait} seconds...")
            time.sleep(self.quota_reset_wait)
            self.quota_error_count = 0  # Reset counter after waiting
        
        # Implement exponential backoff for retries
        for attempt in range(self.max_retries):
            try:
                response = requests.get(endpoint, params=params)
                
                # Check for rate limit response
                if response.status_code == 403 and "quota" in response.text.lower():
                    self.quota_error_count += 1
                    logger.warning(f"YouTube API quota error ({self.quota_error_count}/{self.max_quota_errors})")
                    
                    if attempt < self.max_retries - 1:
                        wait_time = self.base_delay * (2 ** attempt) + random.uniform(1, 3)
                        logger.warning(f"Rate limited by YouTube API. Waiting {wait_time:.2f}s (attempt {attempt+1}/{self.max_retries})")
                        time.sleep(wait_time)
                    continue
                
                response.raise_for_status()
                data = response.json()
                
                # Success! Reset quota error counter
                self.quota_error_count = 0
                return data.get("items", [])
                
            except requests.exceptions.HTTPError as e:
                if e.response.status_code == 403:
                    self.quota_error_count += 1
                    if attempt < self.max_retries - 1:
                        # Calculate backoff with jitter - increased wait times
                        delay = self.base_delay * (2 ** attempt) + random.uniform(1, 5)
                        logger.warning(f"Rate limited by YouTube API. Waiting {delay:.2f}s (attempt {attempt+1}/{self.max_retries})")
                        time.sleep(delay)
                    else:
                        logger.error(f"Error searching YouTube for '{query}' after {self.max_retries} attempts: {e}")
                        return []
                else:
                    logger.error(f"Error searching YouTube for '{query}': {e}")
                    return []
                    
            except Exception as e:
                logger.error(f"Error searching YouTube for '{query}': {e}")
                return []
        
        return []
    
    def get_video_details(self, video_id: str) -> Optional[Dict]:
        """
        Get detailed information for a specific video.
        
        Args:
            video_id: YouTube video ID
            
        Returns:
            Video details dictionary or None if error
        """
        endpoint = f"{self.BASE_URL}/videos"
        params = {
            "key": self.api_key,
            "id": video_id,
            "part": "snippet,contentDetails,statistics"
        }
        
        # Implement exponential backoff for retries
        for attempt in range(self.max_retries):
            try:
                response = requests.get(endpoint, params=params)
                response.raise_for_status()
                data = response.json()
                items = data.get("items", [])
                return items[0] if items else None
                
            except requests.exceptions.HTTPError as e:
                if e.response.status_code == 403:
                    if attempt < self.max_retries - 1:
                        delay = self.base_delay * (2 ** attempt) + random.uniform(0, 1)
                        logger.warning(f"Rate limited by YouTube API. Retrying in {delay:.2f}s (attempt {attempt+1}/{self.max_retries})")
                        time.sleep(delay)
                    else:
                        logger.error(f"Error fetching YouTube video details for ID {video_id}: {e}")
                        return None
                else:
                    logger.error(f"Error fetching YouTube video details for ID {video_id}: {e}")
                    return None
                    
            except Exception as e:
                logger.error(f"Error fetching YouTube video details for ID {video_id}: {e}")
                return None
        
        return None
    
    def find_movie_trailer(self, movie_title: str, release_year: Optional[int] = None) -> Optional[str]:
        """
        Find a trailer for a movie on YouTube.
        
        Args:
            movie_title: Title of the movie
            release_year: Release year of the movie (optional)
            
        Returns:
            YouTube video ID or None if not found
        """
        # Construct search queries - try multiple variations
        search_queries = []
        
        # 1. Title + Year + "official trailer"
        if release_year:
            search_queries.append(f"{movie_title} {release_year} official trailer")
            
        # 2. Title + "official trailer" + Year
        if release_year:
            search_queries.append(f"{movie_title} official trailer {release_year}")
        
        # 3. Just Title + "official trailer"
        search_queries.append(f"{movie_title} official trailer")
        
        # 4. Title + Year + "trailer"
        if release_year:
            search_queries.append(f"{movie_title} {release_year} trailer")
            
        # 5. Just Title + "trailer"
        search_queries.append(f"{movie_title} trailer")
        
        # Try each query until we find a result
        for query in search_queries:
            try:
                results = self.search_video(query, max_results=1)
                if results:
                    video_id = results[0].get("id", {}).get("videoId")
                    if video_id:
                        logger.info(f"Found trailer with query: '{query}'")
                        return video_id
                
                # Add a longer delay between queries to avoid hitting rate limits
                time.sleep(5.0)  # Increased from 0.2
                
            except Exception as e:
                logger.error(f"Error searching with query '{query}': {e}")
                time.sleep(10.0)  # Even longer delay after an exception
        
        logger.warning(f"No trailer found for '{movie_title}'")
        return None
    
    def find_trailers_for_movies(self, movies: List[Dict], save_path: str = None) -> List[Dict]:
        """
        Find trailers for a list of movies.
        
        Args:
            movies: List of movie dictionaries (must contain 'title' and optionally 'release_year')
            save_path: Path to save the results as JSON (if provided)
            
        Returns:
            List of movies with added 'trailer_youtube_id' field
        """
        results = []
        
        for i, movie in enumerate(movies):
            title = movie.get("title")
            year = movie.get("release_year")
            
            if not title:
                logger.warning(f"Skipping movie at index {i}: No title provided")
                continue
            
            logger.info(f"Finding trailer for '{title}' ({year if year else 'unknown year'})...")
            
            try:
                trailer_id = self.find_movie_trailer(title, year)
                
                # Add trailer ID to movie data
                movie_with_trailer = movie.copy()
                movie_with_trailer["trailer_youtube_id"] = trailer_id
                
                results.append(movie_with_trailer)
                
                if trailer_id:
                    logger.info(f"Found trailer: https://www.youtube.com/watch?v={trailer_id}")
                else:
                    logger.warning(f"No trailer found for '{title}'")
                
                # Adaptive rate limiting based on success
                # Longer wait between requests to avoid rate limiting
                if trailer_id:
                    time.sleep(1.0)  # Increased from 0.3
                else:
                    time.sleep(2.0)  # Increased from 1.0
                    
            except Exception as e:
                logger.error(f"Error processing movie '{title}': {e}")
                time.sleep(1.5)  # Even longer wait after exception
        
        # Save results if path provided
        if save_path:
            os.makedirs(os.path.dirname(os.path.abspath(save_path)), exist_ok=True)
            with open(save_path, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            logger.info(f"Saved {len(results)} movies with trailer info to {save_path}")
        
        return results

def find_trailers(api_key: str = None, movies: list = None) -> list:
    """
    Standalone function to find trailers for a list of movies.
    
    Args:
        api_key: YouTube API key (if None, uses from settings)
        movies: List of movie dictionaries to process
        
    Returns:
        List of movies with added trailer information
    """
    if movies is None:
        return []
        
    crawler = YouTubeCrawler(api_key=api_key)
    return crawler.find_trailers_for_movies(movies)

def main():
    # Define data directory paths
    data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
    raw_dir = os.path.join(data_dir, "raw")
    movies_file = os.path.join(raw_dir, "movies", "tmdb_movies.json")
    output_file = os.path.join(raw_dir, "trailers", "movie_trailers.json")
    
    # Ensure directories exist
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    # Check if movies file exists
    if not os.path.exists(movies_file):
        logger.error(f"Movies file not found: {movies_file}")
        logger.info("Please run tmdb_crawler.py first to generate the movies file")
        return
    
    # Load movies from file
    with open(movies_file, 'r', encoding='utf-8') as f:
        movies = json.load(f)
    
    logger.info(f"Loaded {len(movies)} movies from {movies_file}")
    
    # Create crawler and find trailers
    crawler = YouTubeCrawler()
    crawler.find_trailers_for_movies(movies, save_path=output_file)

if __name__ == "__main__":
    main()
