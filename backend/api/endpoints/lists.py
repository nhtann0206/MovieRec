from fastapi import APIRouter, Depends, HTTPException, Body, Query, Path
from typing import List, Optional
from sqlalchemy.orm import Session

from ...database.connection import get_db
from ...database.models import User
from ...database import user_lists
from ..models.schema import (
    WatchLaterItem, WatchLaterCreate, 
    FavoriteItem, FavoriteCreate,
    UserPreference, UserPreferenceCreate,
    FriendResponse, FriendRequest,
    SharedRecommendation, RecommendationCreate
)
from ...utils.auth import get_current_user
from ..endpoints.movies import format_movie_response

router = APIRouter()

# Watch Later endpoints
@router.get("/watchlater", response_model=List[WatchLaterItem])
async def get_watch_later_list(
    skip: int = Query(0, description="Skip first N records"),
    limit: int = Query(20, description="Limit the number of records returned"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get the current user's watch later list"""
    items = user_lists.get_watch_later(db, current_user.user_id, skip, limit)
    
    # Format movie responses
    for item in items:
        if "movie" in item:
            item["movie"] = format_movie_response(item["movie"])
    
    return items

@router.post("/watchlater", status_code=201)
async def add_to_watch_later_list(
    item: WatchLaterCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add a movie to the current user's watch later list"""
    result = user_lists.add_to_watch_later(db, current_user.user_id, item.movie_id)
    
    if not result:
        raise HTTPException(status_code=400, detail="Failed to add movie to watch later list")
        
    return {"id": result.id, "message": "Movie added to watch later list"}

@router.delete("/watchlater/{movie_id}", status_code=200)
async def remove_from_watch_later_list(
    movie_id: int = Path(..., description="Movie ID to remove"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Remove a movie from the current user's watch later list"""
    result = user_lists.remove_from_watch_later(db, current_user.user_id, movie_id)
    
    if not result:
        raise HTTPException(status_code=404, detail="Movie not found in watch later list")
        
    return {"message": "Movie removed from watch later list"}

# Favorites endpoints
@router.get("/favorites", response_model=List[FavoriteItem])
async def get_favorites_list(
    skip: int = Query(0, description="Skip first N records"),
    limit: int = Query(20, description="Limit the number of records returned"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get the current user's favorites list"""
    items = user_lists.get_favorites(db, current_user.user_id, skip, limit)
    
    # Format movie responses
    for item in items:
        if "movie" in item:
            item["movie"] = format_movie_response(item["movie"])
    
    return items

@router.post("/favorites", status_code=201)
async def add_to_favorites_list(
    item: FavoriteCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add a movie to the current user's favorites list"""
    result = user_lists.add_to_favorites(db, current_user.user_id, item.movie_id)
    
    if not result:
        raise HTTPException(status_code=400, detail="Failed to add movie to favorites")
        
    return {"id": result.id, "message": "Movie added to favorites"}

@router.delete("/favorites/{movie_id}", status_code=200)
async def remove_from_favorites_list(
    movie_id: int = Path(..., description="Movie ID to remove"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Remove a movie from the current user's favorites list"""
    result = user_lists.remove_from_favorites(db, current_user.user_id, movie_id)
    
    if not result:
        raise HTTPException(status_code=404, detail="Movie not found in favorites")
        
    return {"message": "Movie removed from favorites"}

# User preferences endpoints
@router.get("/preferences", response_model=UserPreference)
async def get_preferences(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get the current user's preferences"""
    preferences = user_lists.get_user_preferences(db, current_user.user_id)
    
    if not preferences:
        # Create default preferences if none exist
        preferences = user_lists.update_user_preferences(db, current_user.user_id, {})
        if not preferences:
            raise HTTPException(status_code=500, detail="Failed to create default preferences")
    
    return preferences

@router.put("/preferences", response_model=UserPreference)
async def update_preferences(
    preferences: UserPreferenceCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update the current user's preferences"""
    result = user_lists.update_user_preferences(
        db, 
        current_user.user_id, 
        preferences.model_dump()
    )
    
    if not result:
        raise HTTPException(status_code=400, detail="Failed to update preferences")
        
    return result

# Friends endpoints
@router.get("/friends", response_model=List[FriendResponse])
async def get_friends_list(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get the current user's friends"""
    friends = user_lists.get_friends(db, current_user.user_id)
    return friends

@router.get("/friends/requests", response_model=List[FriendResponse])
async def get_friend_requests(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get pending friend requests for the current user"""
    requests = user_lists.get_friend_requests(db, current_user.user_id)
    return requests

@router.post("/friends/request", status_code=201)
async def send_friend_request(
    request: FriendRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Send a friend request to another user"""
    result = user_lists.send_friend_request(db, current_user.user_id, request.friend_id)
    
    if not result:
        raise HTTPException(status_code=400, detail="Failed to send friend request")
        
    return {"id": result.id, "message": "Friend request sent"}

@router.put("/friends/requests/{request_id}/{action}", status_code=200)
async def respond_to_friend_request(
    request_id: int = Path(..., description="Friend request ID"),
    action: str = Path(..., description="Action to take (accept, reject, block)"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Respond to a friend request"""
    if action not in ["accept", "reject", "block"]:
        raise HTTPException(status_code=400, detail="Invalid action")
    
    result = user_lists.update_friend_status(db, request_id, current_user.user_id, action)
    
    if not result:
        raise HTTPException(status_code=404, detail="Friend request not found")
        
    return {"message": f"Friend request {action}ed"}

# Recommendations endpoints
@router.get("/recommendations/received", response_model=List[SharedRecommendation])
async def get_received_recommendations(
    include_viewed: bool = Query(False, description="Include already viewed recommendations"),
    limit: int = Query(50, description="Maximum number of recommendations to return"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get recommendations received by the current user"""
    recommendations = user_lists.get_received_recommendations(db, current_user.user_id, include_viewed, limit)
    return recommendations

@router.post("/recommendations/share", status_code=201)
async def share_recommendation(
    recommendation: RecommendationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Share a movie recommendation with another user"""
    result = user_lists.share_recommendation(
        db, 
        current_user.user_id, 
        recommendation.recipient_id, 
        recommendation.movie_id, 
        recommendation.message
    )
    
    if not result:
        raise HTTPException(status_code=400, detail="Failed to share recommendation")
        
    return {"id": result.id, "message": "Recommendation shared successfully"}

@router.put("/recommendations/{recommendation_id}/mark-viewed", status_code=200)
async def mark_recommendation_viewed(
    recommendation_id: int = Path(..., description="Recommendation ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Mark a recommendation as viewed"""
    result = user_lists.mark_recommendation_viewed(db, recommendation_id, current_user.user_id)
    
    if not result:
        raise HTTPException(status_code=404, detail="Recommendation not found")
        
    return {"message": "Recommendation marked as viewed"}
