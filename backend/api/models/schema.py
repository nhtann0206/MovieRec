from pydantic import BaseModel, Field, EmailStr, ConfigDict
from typing import List, Optional, Dict, Any
from datetime import datetime

# Movie schemas
class MovieBase(BaseModel):
    title: str
    description: str

class MovieResponse(MovieBase):
    movie_id: int
    poster_url: str = ""  # Default empty string
    release_year: int = 0  # Default value
    rating: float
    genres: List[str] = []  # List of genre names as strings
    
    model_config = ConfigDict(from_attributes=True)

class MovieDetail(MovieResponse):
    actors: List[str] = []  # List of actor names as strings
    director: str = ""  # Default empty string
    trailer_youtube_id: Optional[str] = None
    
    model_config = ConfigDict(from_attributes=True)

# User schemas
class UserBase(BaseModel):
    email: EmailStr
    username: str

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    user_id: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

# History schemas
class ViewHistoryItem(BaseModel):
    user_id: int
    movie_id: int
    viewed_at: datetime
    movie: Optional[MovieResponse] = None
    
    model_config = ConfigDict(from_attributes=True)

# Review schemas
class MovieReviewBase(BaseModel):
    movie_id: int
    review_text: str
    rating: float = Field(..., ge=0, le=10)

class MovieReviewCreate(MovieReviewBase):
    pass

class MovieReview(MovieReviewBase):
    review_id: int
    user_id: int
    created_at: datetime
    sentiment: Optional[str] = None
    sentiment_score: Optional[float] = None
    
    model_config = ConfigDict(from_attributes=True)

class MovieReviewResponse(MovieReview):
    # Additional fields could be added here if needed in the future
    pass

# Search schemas
class SearchQuery(BaseModel):
    """Schema for movie search queries"""
    query_text: str
    skip: int = 0
    limit: int = 20
    use_vector_search: bool = True

# Authentication schemas
class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse

# Password reset schema
class PasswordReset(BaseModel):
    token: str
    new_password: str

# Watch Later schemas
class WatchLaterItem(BaseModel):
    id: int
    user_id: int
    movie_id: int
    added_at: datetime
    movie: Optional[MovieResponse] = None
    
    model_config = ConfigDict(from_attributes=True)

class WatchLaterCreate(BaseModel):
    movie_id: int

# Favorite schemas
class FavoriteItem(BaseModel):
    id: int
    user_id: int
    movie_id: int
    added_at: datetime
    movie: Optional[MovieResponse] = None
    
    model_config = ConfigDict(from_attributes=True)

class FavoriteCreate(BaseModel):
    movie_id: int

# User preferences schemas
class UserPreferenceBase(BaseModel):
    preferred_genres: Optional[List[str]] = None
    preferred_era: Optional[Dict[str, int]] = None
    preferred_directors: Optional[List[str]] = None
    max_movie_length: Optional[int] = None

class UserPreferenceCreate(UserPreferenceBase):
    pass

class UserPreference(UserPreferenceBase):
    user_id: int
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

# Friend schemas
class FriendBase(BaseModel):
    user_id: int
    friend_id: int
    status: str

class FriendRequest(BaseModel):
    friend_id: int

class FriendResponse(BaseModel):
    id: int
    user_id: int
    status: str
    created_at: datetime
    user: Optional[Dict[str, Any]] = None
    
    model_config = ConfigDict(from_attributes=True)

# Shared recommendation schemas
class RecommendationBase(BaseModel):
    movie_id: int
    recipient_id: int
    message: Optional[str] = None

class RecommendationCreate(RecommendationBase):
    pass

class SharedRecommendation(BaseModel):
    id: int
    user_id: int
    recipient_id: int
    movie_id: int
    message: Optional[str] = None
    created_at: datetime
    viewed: bool
    movie: Optional[Dict[str, Any]] = None
    user: Optional[Dict[str, Any]] = None
    
    model_config = ConfigDict(from_attributes=True)

# Dashboard schemas
class ContinueWatchingItem(BaseModel):
    movie: MovieResponse
    progress: float
    last_watched: datetime
    
    model_config = ConfigDict(from_attributes=True)

class DashboardData(BaseModel):
    continue_watching: List[ContinueWatchingItem]
    recommendations: List[MovieResponse]
    trending_now: List[MovieResponse]
    seasonal_picks: Optional[List[MovieResponse]] = None
