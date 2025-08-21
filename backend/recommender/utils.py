from sqlalchemy.orm import Session
import numpy as np
from typing import List, Dict, Any, Optional
import logging

from ..database.models import Movie, User, MovieReview

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def calculate_cosine_similarity(vec1: List[float], vec2: List[float]) -> float:
    """
    Calculate cosine similarity between two vectors.
    
    Args:
        vec1: First vector
        vec2: Second vector
        
    Returns:
        Cosine similarity (0-1)
    """
    try:
        # Convert to numpy arrays
        a = np.array(vec1)
        b = np.array(vec2)
        
        # Calculate cosine similarity
        return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))
    except Exception as e:
        logger.error(f"Error calculating cosine similarity: {e}")
        return 0.0

def weight_by_sentiment(recommendations: List[Movie], db: Session, user_id: int) -> List[tuple]:
    """
    Weight recommendations by sentiment analysis of reviews.
    
    Args:
        recommendations: List of movie recommendations
        db: Database session
        user_id: ID of the user
        
    Returns:
        List of tuples (movie, score) sorted by score
    """
    try:
        # Get movie IDs
        movie_ids = [movie.movie_id for movie in recommendations]
        
        # Get user's sentiment preferences
        user_sentiment = get_user_sentiment_profile(db, user_id)
        
        # Get average sentiment for each movie
        movie_sentiments = {}
        for movie_id in movie_ids:
            # Get average sentiment score for the movie
            reviews = db.query(MovieReview).filter(MovieReview.movie_id == movie_id).all()
            if reviews:
                sentiment_scores = [
                    review.sentiment_score for review in reviews 
                    if review.sentiment_score is not None
                ]
                
                if sentiment_scores:
                    avg_sentiment = sum(sentiment_scores) / len(sentiment_scores)
                    movie_sentiments[movie_id] = avg_sentiment
        
        # Calculate final scores
        weighted_recommendations = []
        for movie in recommendations:
            base_score = 1.0  # Default score
            
            # Adjust score based on sentiment similarity
            if movie.movie_id in movie_sentiments and user_sentiment is not None:
                # How close is this movie's sentiment to what the user likes?
                # If the user prefers positive movies (high user_sentiment) and this movie is positive,
                # or if the user prefers negative movies and this movie is negative, the score goes up
                sentiment_match = 1.0 - abs(user_sentiment - movie_sentiments[movie.movie_id])
                base_score *= (1.0 + sentiment_match)
            
            weighted_recommendations.append((movie, base_score))
        
        # Sort by score (highest first)
        weighted_recommendations.sort(key=lambda x: x[1], reverse=True)
        
        return weighted_recommendations
        
    except Exception as e:
        logger.error(f"Error weighting by sentiment: {e}")
        # Return original list with default scores
        return [(movie, 1.0) for movie in recommendations]

def get_user_sentiment_profile(db: Session, user_id: int) -> Optional[float]:
    """
    Get a user's sentiment profile based on their reviews.
    
    Args:
        db: Database session
        user_id: ID of the user
        
    Returns:
        Average sentiment score for movies the user rated highly, or None if no reviews
    """
    try:
        # Get the user's high-rated reviews
        high_reviews = db.query(MovieReview).filter(
            MovieReview.user_id == user_id,
            MovieReview.rating >= 7.0  # Consider 7+ as high rating
        ).all()
        
        if high_reviews:
            # Get the sentiment scores for these reviews
            sentiment_scores = [
                review.sentiment_score for review in high_reviews 
                if review.sentiment_score is not None
            ]
            
            if sentiment_scores:
                # Return the average sentiment
                return sum(sentiment_scores) / len(sentiment_scores)
        
        return None
        
    except Exception as e:
        logger.error(f"Error getting user sentiment profile: {e}")
        return None
