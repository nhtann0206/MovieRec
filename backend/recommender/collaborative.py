from sqlalchemy.orm import Session
import numpy as np
from typing import List, Dict, Any, Optional
import logging
from collections import defaultdict

from ..database.models import Movie, User, ViewHistory, MovieReview

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_collaborative_recommendations(
    db: Session,
    user_id: int,
    limit: int = 10,
    exclude_ids: List[int] = None
) -> List[Movie]:
    """
    Get collaborative filtering movie recommendations for a user.
    
    This approach finds users with similar taste and recommends movies they liked.
    
    Args:
        db: Database session
        user_id: ID of the user to get recommendations for
        limit: Maximum number of recommendations to return
        exclude_ids: List of movie IDs to exclude (e.g., already watched movies)
        
    Returns:
        List of recommended movies
    """
    if exclude_ids is None:
        exclude_ids = []
        
    try:
        # Get similar users
        similar_users = find_similar_users(db, user_id)
        if not similar_users:
            logger.warning(f"No similar users found for user {user_id}")
            # Fall back to popularity-based recommendation
            return get_popular_movies(db, limit, exclude_ids)
        
        # Get movies that similar users liked
        user_ids = [user_id for user_id, _ in similar_users]
        movie_scores = get_movies_liked_by_users(db, user_ids)
        
        # Filter out movies the user has already seen
        filtered_movie_scores = [(movie_id, score) for movie_id, score in movie_scores if movie_id not in exclude_ids]
        
        # Sort by score and get the top movies
        top_movie_ids = [movie_id for movie_id, _ in sorted(filtered_movie_scores, key=lambda x: x[1], reverse=True)[:limit]]
        
        # Get the movies from the database
        if not top_movie_ids:
            return []
            
        recommended_movies = db.query(Movie).filter(Movie.movie_id.in_(top_movie_ids)).all()
        
        # Sort them in the same order as top_movie_ids
        sorted_recommendations = sorted(
            recommended_movies,
            key=lambda movie: top_movie_ids.index(movie.movie_id)
        )
        
        return sorted_recommendations
        
    except Exception as e:
        logger.error(f"Error getting collaborative recommendations: {e}")
        return []

def find_similar_users(db: Session, user_id: int, top_n: int = 10) -> List[tuple]:
    """
    Find users with similar taste based on viewing history and reviews.
    
    Args:
        db: Database session
        user_id: ID of the target user
        top_n: Number of similar users to return
        
    Returns:
        List of tuples (user_id, similarity_score)
    """
    try:
        # Get target user's viewing history
        target_views = set([
            vh.movie_id for vh in db.query(ViewHistory).filter(ViewHistory.user_id == user_id).all()
        ])
        
        # Get target user's reviews
        target_reviews = {
            review.movie_id: review.rating 
            for review in db.query(MovieReview).filter(MovieReview.user_id == user_id).all()
        }
        
        # If user has no history, return empty list
        if not target_views and not target_reviews:
            return []
        
        # Find all other users
        other_users = db.query(User.user_id).filter(User.user_id != user_id).all()
        
        # Calculate similarity for each user
        user_similarities = []
        for other_id, in other_users:
            # Get other user's viewing history
            other_views = set([
                vh.movie_id for vh in db.query(ViewHistory).filter(ViewHistory.user_id == other_id).all()
            ])
            
            # Get other user's reviews
            other_reviews = {
                review.movie_id: review.rating 
                for review in db.query(MovieReview).filter(MovieReview.user_id == other_id).all()
            }
            
            # Calculate Jaccard similarity for views (what percentage of movies are in common)
            view_similarity = 0
            if target_views or other_views:  # Avoid division by zero
                intersection = len(target_views.intersection(other_views))
                union = len(target_views.union(other_views))
                view_similarity = intersection / union if union > 0 else 0
            
            # Calculate rating similarity
            rating_similarity = 0
            common_reviews = set(target_reviews.keys()).intersection(set(other_reviews.keys()))
            if common_reviews:
                # Calculate how close the ratings are
                differences = [
                    abs(target_reviews[movie_id] - other_reviews[movie_id]) / 10.0  # Normalize by max rating
                    for movie_id in common_reviews
                ]
                rating_similarity = 1 - (sum(differences) / len(differences))
            
            # Combine the similarities
            # Give more weight to ratings
            overall_similarity = 0.3 * view_similarity + 0.7 * rating_similarity
            
            # Only add if there's some similarity
            if overall_similarity > 0:
                user_similarities.append((other_id, overall_similarity))
        
        # Sort by similarity (highest first)
        user_similarities.sort(key=lambda x: x[1], reverse=True)
        
        # Return top N users
        return user_similarities[:top_n]
        
    except Exception as e:
        logger.error(f"Error finding similar users: {e}")
        return []

def get_movies_liked_by_users(db: Session, user_ids: List[int]) -> List[tuple]:
    """
    Get movies liked by a list of users, with a score for each movie.
    
    Args:
        db: Database session
        user_ids: List of user IDs
        
    Returns:
        List of tuples (movie_id, score)
    """
    try:
        # Score based on views and reviews
        movie_scores = defaultdict(float)
        
        # Add scores from views
        views = db.query(ViewHistory).filter(ViewHistory.user_id.in_(user_ids)).all()
        for view in views:
            movie_scores[view.movie_id] += 1.0  # Base score for viewing
            
        # Add scores from reviews (weighted by rating)
        reviews = db.query(MovieReview).filter(MovieReview.user_id.in_(user_ids)).all()
        for review in reviews:
            # Normalize rating to 0-1 range and give it more weight
            normalized_rating = review.rating / 10.0
            movie_scores[review.movie_id] += 2.0 * normalized_rating
            
        # Convert to list of tuples
        return [(movie_id, score) for movie_id, score in movie_scores.items()]
        
    except Exception as e:
        logger.error(f"Error getting movies liked by users: {e}")
        return []

def get_popular_movies(db: Session, limit: int = 10, exclude_ids: List[int] = None) -> List[Movie]:
    """
    Get popular movies based on views and ratings.
    
    Args:
        db: Database session
        limit: Maximum number of movies to return
        exclude_ids: List of movie IDs to exclude
        
    Returns:
        List of popular movies
    """
    from sqlalchemy import func, desc
    
    try:
        if exclude_ids is None:
            exclude_ids = []
            
        # Count views for each movie
        view_counts = db.query(
            ViewHistory.movie_id,
            func.count(ViewHistory.id).label('view_count')
        ).group_by(ViewHistory.movie_id).subquery()
        
        # Get average ratings for each movie
        rating_avgs = db.query(
            MovieReview.movie_id,
            func.avg(MovieReview.rating).label('avg_rating')
        ).group_by(MovieReview.movie_id).subquery()
        
        # Build query
        query = db.query(Movie)
        
        # Exclude movies
        if exclude_ids:
            query = query.filter(~Movie.movie_id.in_(exclude_ids))
        
        # Join with view counts and ratings
        query = query.outerjoin(
            view_counts,
            Movie.movie_id == view_counts.c.movie_id
        ).outerjoin(
            rating_avgs,
            Movie.movie_id == rating_avgs.c.movie_id
        )
        
        # Order by combination of view count, rating average, and overall rating
        query = query.order_by(
            desc(func.coalesce(view_counts.c.view_count, 0)),
            desc(func.coalesce(rating_avgs.c.avg_rating, 0)),
            desc(Movie.rating)
        )
        
        # Get the results
        return query.limit(limit).all()
        
    except Exception as e:
        logger.error(f"Error getting popular movies: {e}")
        return []
