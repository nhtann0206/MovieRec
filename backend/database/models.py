from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Table, Boolean, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import JSONB
import datetime
from typing import List, Optional
from pgvector.sqlalchemy import Vector  # Import the Vector type from pgvector

from .connection import Base

# Ensure the association table is defined correctly
movie_genres = Table(
    "movie_genres",
    Base.metadata,
    Column("movie_id", Integer, ForeignKey("movies.movie_id"), primary_key=True),
    Column("genre_id", Integer, ForeignKey("genres.genre_id"), primary_key=True),
)

# Define the movie_actor association table for many-to-many relationship
movie_actor_association = Table(
    "movie_actor",
    Base.metadata,
    Column("movie_id", Integer, ForeignKey("movies.movie_id")),
    Column("actor_id", Integer, ForeignKey("actors.actor_id")),
)

# Make sure the Genre model has a properly defined relationship to Movie
class Genre(Base):
    """Genre model for categorizing movies"""
    __tablename__ = "genres"
    
    genre_id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True)
    
    # This is the back-reference to the Movie relationship
    # Make sure this matches the name used in the Movie model
    movies = relationship("Movie", secondary="movie_genres", back_populates="genres")

class Actor(Base):
    __tablename__ = "actors"
    
    actor_id = Column(Integer, primary_key=True)
    name = Column(String(100), index=True)
    
    # Relationship
    movies = relationship("Movie", secondary=movie_actor_association, back_populates="actors")

# Make sure the Movie model has a properly defined relationship to Genre
class Movie(Base):
    """Movie model for storing movie information"""
    __tablename__ = "movies"
    
    movie_id = Column(Integer, primary_key=True, index=True)
    tmdb_id = Column(Integer, unique=True)  # External TMDb ID
    title = Column(String(255), index=True, nullable=False)
    description = Column(Text)
    poster_url = Column(String(512))
    trailer_youtube_id = Column(String(20))
    release_year = Column(Integer)
    rating = Column(Float, default=0.0)
    director = Column(String(255))
    
    # Change the embedding column to use pgvector's Vector type
    description_embedding = Column(Vector(1536))  # Vector type with 1536 dimensions
    
    # Define the genres relationship 
    genres = relationship("Genre", secondary="movie_genres", back_populates="movies")
    # Fix the back_populates property name to match property in Actor class
    actors = relationship("Actor", secondary=movie_actor_association, back_populates="movies")
    reviews = relationship("MovieReview", back_populates="movie")
    view_history = relationship("ViewHistory", back_populates="movie")
    in_watch_later = relationship("WatchLater", back_populates="movie")
    favorited_by = relationship("Favorite", back_populates="movie")

# Define these classes before the User class to avoid forward reference issues
class Friend(Base):
    __tablename__ = "friends"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), index=True)
    friend_id = Column(Integer, ForeignKey("users.user_id"), index=True)
    status = Column(String(20), default="pending")  # pending, accepted, rejected, blocked
    created_at = Column(DateTime, default=lambda: datetime.datetime.now(datetime.UTC))
    updated_at = Column(DateTime, default=lambda: datetime.datetime.now(datetime.UTC))
    
    # Relationships - these will be defined after User class is defined
    user = relationship("User", foreign_keys=[user_id], back_populates="friends")
    friend = relationship("User", foreign_keys=[friend_id], back_populates="friend_of")

class SharedRecommendation(Base):
    __tablename__ = "shared_recommendations"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), index=True)
    recipient_id = Column(Integer, ForeignKey("users.user_id"), index=True)
    movie_id = Column(Integer, ForeignKey("movies.movie_id"))
    message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.datetime.now(datetime.UTC))
    viewed = Column(Boolean, default=False)
    
    # Relationships - these will be defined after User class is defined
    user = relationship("User", foreign_keys=[user_id], back_populates="shared_recommendations")
    recipient = relationship("User", foreign_keys=[recipient_id], back_populates="received_recommendations")
    movie = relationship("Movie")

class User(Base):
    """User model with authentication capabilities"""
    __tablename__ = "users"
    
    user_id = Column(Integer, primary_key=True, index=True)
    email = Column(String(100), unique=True, index=True)
    username = Column(String(50), unique=True)
    hashed_password = Column(String(255))
    created_at = Column(DateTime, default=lambda: datetime.datetime.now(datetime.UTC))
    
    # Change to use pgvector's Vector type
    profile_embedding = Column(Vector(1536))  # Vector type with 1536 dimensions
    
    # Relationships
    reviews = relationship("MovieReview", back_populates="user")
    view_history = relationship("ViewHistory", back_populates="user")
    search_history = relationship("SearchHistory", back_populates="user")
    watch_later = relationship("WatchLater", back_populates="user", cascade="all, delete-orphan")
    favorites = relationship("Favorite", back_populates="user", cascade="all, delete-orphan")
    preferences = relationship("UserPreference", back_populates="user", uselist=False, cascade="all, delete-orphan")
    friends = relationship("Friend", foreign_keys=[Friend.user_id], back_populates="user", cascade="all, delete-orphan")
    friend_of = relationship("Friend", foreign_keys=[Friend.friend_id], back_populates="friend", cascade="all, delete-orphan")
    shared_recommendations = relationship("SharedRecommendation", foreign_keys=[SharedRecommendation.user_id], back_populates="user", cascade="all, delete-orphan")
    received_recommendations = relationship("SharedRecommendation", foreign_keys=[SharedRecommendation.recipient_id], back_populates="recipient", cascade="all, delete-orphan")
    
    def set_password(self, password: str):
        """Hash and set the user password"""
        import bcrypt
        # Generate salt and hash the password
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        self.hashed_password = hashed.decode('utf-8')
        
    def verify_password(self, password: str) -> bool:
        """Verify if the provided password matches the stored hash"""
        import bcrypt
        if not self.hashed_password:
            return False
        return bcrypt.checkpw(password.encode('utf-8'), self.hashed_password.encode('utf-8'))

class MovieReview(Base):
    __tablename__ = "movie_reviews"
    
    review_id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    movie_id = Column(Integer, ForeignKey("movies.movie_id"))
    review_text = Column(Text)
    rating = Column(Float)  # 0-10 scale
    created_at = Column(DateTime, default=lambda: datetime.datetime.now(datetime.UTC))
    
    # Sentiment analysis results from Gemini LLM
    sentiment = Column(String(20))  # "POSITIVE", "NEGATIVE", "NEUTRAL"
    sentiment_score = Column(Float)
    sentiment_details = Column(JSONB, nullable=True)  # Additional analysis details
    
    # Relationships
    user = relationship("User", back_populates="reviews")
    movie = relationship("Movie", back_populates="reviews")

class ViewHistory(Base):
    __tablename__ = "view_history"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    movie_id = Column(Integer, ForeignKey("movies.movie_id"))
    viewed_at = Column(DateTime, default=lambda: datetime.datetime.now(datetime.UTC))
    watch_duration = Column(Integer, nullable=True)  # Duration in seconds
    completed = Column(Boolean, default=False)  # Whether the movie was watched completely
    watch_progress = Column(Float, default=0.0)  # 0.0 to 1.0 representing progress through the movie
    
    # Relationships
    user = relationship("User", back_populates="view_history")
    movie = relationship("Movie", back_populates="view_history")

class SearchHistory(Base):
    __tablename__ = "search_history"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.user_id"))
    query_text = Column(String(255))
    timestamp = Column(DateTime, default=lambda: datetime.datetime.now(datetime.UTC))
    results_count = Column(Integer)
    results_clicked = Column(JSONB, nullable=True)  # List of movie_ids that were clicked
    
    # Relationship
    user = relationship("User", back_populates="search_history")

class WatchLater(Base):
    __tablename__ = "watch_later"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), index=True)
    movie_id = Column(Integer, ForeignKey("movies.movie_id"))
    added_at = Column(DateTime, default=lambda: datetime.datetime.now(datetime.UTC))
    
    # Relationships
    user = relationship("User", back_populates="watch_later")
    movie = relationship("Movie", back_populates="in_watch_later")

class Favorite(Base):
    __tablename__ = "favorites"
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), index=True)
    movie_id = Column(Integer, ForeignKey("movies.movie_id"))
    added_at = Column(DateTime, default=lambda: datetime.datetime.now(datetime.UTC))
    
    # Relationships
    user = relationship("User", back_populates="favorites")
    movie = relationship("Movie", back_populates="favorited_by")

class UserPreference(Base):
    __tablename__ = "user_preferences"
    
    user_id = Column(Integer, ForeignKey("users.user_id"), primary_key=True)
    preferred_genres = Column(JSONB, nullable=True) 
    preferred_era = Column(JSONB, nullable=True) 
    preferred_directors = Column(JSONB, nullable=True) 
    max_movie_length = Column(Integer, nullable=True) 
    updated_at = Column(DateTime, default=lambda: datetime.datetime.now(datetime.UTC))
    
    # Relationship
    user = relationship("User", back_populates="preferences")
