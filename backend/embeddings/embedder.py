import numpy as np
import logging
from typing import List, Optional, Dict, Any
import os
import google.generativeai as genai
import time

# Try to import tenacity, but provide fallback if not available
try:
    from tenacity import retry, stop_after_attempt, wait_random_exponential
    has_tenacity = True
except ImportError:
    has_tenacity = False
    # Simple retry decorator as fallback
    def retry(wait=None, stop=None):
        def decorator(func):
            def wrapper(*args, **kwargs):
                max_attempts = 3
                for attempt in range(max_attempts):
                    try:
                        return func(*args, **kwargs)
                    except Exception as e:
                        if attempt == max_attempts - 1:  # Last attempt
                            raise
                        # Simple exponential backoff
                        sleep_time = 2 ** attempt + 1
                        logger.warning(f"Retry attempt {attempt+1}/{max_attempts} after error: {e}. Sleeping for {sleep_time}s")
                        time.sleep(sleep_time)
            return wrapper
        return decorator

from ..config.settings import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Set Gemini API key from settings
genai.configure(api_key=settings.GEMINI_API_KEY)

# Define the retry decorator based on whether tenacity is available
if has_tenacity:
    embedding_retry = retry(wait=wait_random_exponential(min=1, max=10), stop=stop_after_attempt(3))
else:
    embedding_retry = retry()

@embedding_retry
def get_embedding(text: str, model: str = "embedding-001") -> List[float]:
    """
    Get embedding for text using Google Gemini API.
    
    Args:
        text: Text to embed
        model: Embedding model name
    
    Returns:
        List of embedding values
    """
    try:
        # Ensure text is not empty
        if not text or len(text.strip()) == 0:
            text = "Empty description"
            
        # Truncate text if too long (API limit is ~8000 tokens)
        if len(text) > 8000:
            text = text[:8000]
        
        # Log which model we're using
        logger.info(f"Getting embedding using Gemini model: {model}")
        
        # Get embedding from Gemini API
        embedding = genai.embed_content(
            model=model,
            content=text,
            task_type="retrieval_document"
        )
        
        # Extract embedding from response
        values = embedding["embedding"]
        
        # Check dimension
        logger.info(f"Received embedding with dimension: {len(values)}")
        
        # Return embedding as list of floats
        return values
    except Exception as e:
        logger.error(f"Error getting embedding for text: {e}")
        # Return zero vector of correct dimension (768 for Gemini embeddings)
        return [0.0] * 768

def get_movie_embedding(title: str, description: str) -> List[float]:
    """
    Get embedding for a movie based on title and description.
    
    Args:
        title: Movie title
        description: Movie description
    
    Returns:
        List of embedding values (dimension 768 for Gemini)
    """
    try:
        # Combine title and description
        text = f"{title}. {description}"
        
        # Get embedding
        embedding = get_embedding(text)
        
        # Verify embedding dimension - Gemini returns 768 dimensions by default
        if len(embedding) != 768:
            logger.warning(f"Embedding dimension mismatch for '{title}': got {len(embedding)}, expecting 768")
            
            # Force correct dimension
            if len(embedding) < 768:
                embedding = embedding + [0.0] * (768 - len(embedding))
            else:
                embedding = embedding[:768]
                
        return embedding
    except Exception as e:
        logger.error(f"Error getting movie embedding: {e}")
        # Return zero vector of correct dimension
        return [0.0] * 768

def get_user_profile_embedding(
    watched_movies: List[Dict[str, Any]], 
    reviews: List[Dict[str, Any]]
) -> List[float]:
    """
    Create a user profile embedding based on their movie history and reviews.
    
    Args:
        watched_movies: List of movies the user has watched
        reviews: List of reviews the user has written
        
    Returns:
        A list of floats representing the user's profile embedding
    """
    # Create a profile text based on user behavior
    profile_text = "User profile based on:\n"
    
    # Add watched movies
    if watched_movies:
        profile_text += "Watched movies:\n"
        for movie in watched_movies[:20]:  # Limit to 20 movies
            profile_text += f"- {movie['title']} ({movie['release_year']})\n"
    
    # Add reviews
    if reviews:
        profile_text += "Movie preferences based on reviews:\n"
        for review in reviews[:10]:  # Limit to 10 reviews
            profile_text += f"- {review['movie_title']}: {review['rating']}/10, {review['review_text'][:100]}...\n"
    
    # Get the embedding
    embedding = get_embedding(profile_text)
    
    # Verify embedding dimension
    if len(embedding) != 768:
        logger.warning(f"Embedding dimension mismatch: expected 768, got {len(embedding)}")
        # Pad or truncate to 768 dimensions if necessary
        if len(embedding) < 768:
            embedding = embedding + [0.0] * (768 - len(embedding))
        else:
            embedding = embedding[:768]
    
    return embedding
