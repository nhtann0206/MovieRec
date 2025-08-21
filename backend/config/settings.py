import os
from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings  # Use pydantic_settings instead of pydantic
from pydantic import AnyHttpUrl

class Settings(BaseSettings):
    # API settings
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Movie Recommendation System"
    
    # CORS settings
    CORS_ORIGINS: List[AnyHttpUrl] = ["http://localhost:3000", "http://localhost:8000"]
    
    # Database settings
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/movie_recommender")
    
    # API Keys
    TMDB_API_KEY: str = os.getenv("TMDB_API_KEY", "")
    YOUTUBE_API_KEY: str = os.getenv("YOUTUBE_API_KEY", "")
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    
    # Security settings
    SECRET_KEY: str = os.getenv("SECRET_KEY", "supersecretkey")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30 * 24 * 60 

    # Development settings
    ALLOW_USER_OVERWRITE: bool = os.getenv("ALLOW_USER_OVERWRITE", "false").lower() == "true"

    # Server settings
    PORT: int = int(os.getenv("PORT", 8000))
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"

    class Config:
        env_file = ".env"

settings = Settings()
