"""Migration script to add user lists tables using direct SQL"""
from sqlalchemy import create_engine, text
import os
import sys
import logging
from datetime import datetime

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))

# Import settings but NOT the Base or models which cause conflicts
from backend.config.settings import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_tables():
    """Create the new tables using direct SQL statements"""
    # Connect to the database
    engine = create_engine(settings.DATABASE_URL)
    
    # Define SQL statements for each table
    sql_statements = {
        "watch_later": """
            CREATE TABLE IF NOT EXISTS watch_later (
                id SERIAL PRIMARY KEY,
                user_id INTEGER REFERENCES users(user_id),
                movie_id INTEGER REFERENCES movies(movie_id),
                added_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                CONSTRAINT unique_user_movie UNIQUE (user_id, movie_id)
            );
            CREATE INDEX IF NOT EXISTS idx_watch_later_user ON watch_later(user_id);
        """,
        
        "favorites": """
            CREATE TABLE IF NOT EXISTS favorites (
                id SERIAL PRIMARY KEY,
                user_id INTEGER REFERENCES users(user_id),
                movie_id INTEGER REFERENCES movies(movie_id),
                added_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                CONSTRAINT unique_user_movie_fav UNIQUE (user_id, movie_id)
            );
            CREATE INDEX IF NOT EXISTS idx_favorites_user ON favorites(user_id);
        """,
        
        "user_preferences": """
            CREATE TABLE IF NOT EXISTS user_preferences (
                user_id INTEGER PRIMARY KEY REFERENCES users(user_id),
                preferred_genres JSONB,
                preferred_era JSONB,
                preferred_directors JSONB,
                max_movie_length INTEGER,
                updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
            );
        """,
        
        "friends": """
            CREATE TABLE IF NOT EXISTS friends (
                id SERIAL PRIMARY KEY,
                user_id INTEGER REFERENCES users(user_id),
                friend_id INTEGER REFERENCES users(user_id),
                status VARCHAR(20) DEFAULT 'pending',
                created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                CONSTRAINT unique_friendship UNIQUE (user_id, friend_id)
            );
            CREATE INDEX IF NOT EXISTS idx_friends_user ON friends(user_id);
            CREATE INDEX IF NOT EXISTS idx_friends_friend ON friends(friend_id);
        """,
        
        "shared_recommendations": """
            CREATE TABLE IF NOT EXISTS shared_recommendations (
                id SERIAL PRIMARY KEY,
                user_id INTEGER REFERENCES users(user_id),
                recipient_id INTEGER REFERENCES users(user_id),
                movie_id INTEGER REFERENCES movies(movie_id),
                message TEXT,
                created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
                viewed BOOLEAN DEFAULT FALSE
            );
            CREATE INDEX IF NOT EXISTS idx_recommendations_user ON shared_recommendations(user_id);
            CREATE INDEX IF NOT EXISTS idx_recommendations_recipient ON shared_recommendations(recipient_id);
        """
    }
    
    with engine.connect() as conn:
        # Check if tables exist first
        for table_name in sql_statements.keys():
            try:
                result = conn.execute(text(f"SELECT to_regclass('public.{table_name}')"))
                exists = result.scalar() is not None
                
                if exists:
                    logger.info(f"Table {table_name} already exists")
                else:
                    # Execute the create table statement
                    conn.execute(text(sql_statements[table_name]))
                    conn.commit()
                    logger.info(f"Created table: {table_name}")
                    
            except Exception as e:
                logger.error(f"Error creating table {table_name}: {e}")
                conn.rollback()
    
    logger.info("Migration completed")

if __name__ == "__main__":
    create_tables()
