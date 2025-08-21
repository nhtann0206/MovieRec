import logging
import sqlalchemy
import os  # Added missing import
from sqlalchemy import text, create_engine
from .connection import engine, Base
from . import models
from ..config.settings import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_database():
    """Create the database if it doesn't exist"""
    logger.info("Checking if database exists...")
    
    # Extract database name from connection string
    db_name = settings.DATABASE_URL.split("/")[-1]
    
    # Create a temporary engine to connect to the default 'postgres' database
    temp_url = settings.DATABASE_URL.rsplit("/", 1)[0] + "/postgres"
    temp_engine = create_engine(temp_url)
    
    try:
        # First check if database exists
        with temp_engine.connect() as conn:
            result = conn.execute(text(f"SELECT 1 FROM pg_database WHERE datname = '{db_name}'"))
            exists = result.scalar() is not None
        
        # If database doesn't exist, create it
        if not exists:
            logger.info(f"Creating database '{db_name}'...")
            # Create a separate connection with AUTOCOMMIT isolation level
            with temp_engine.connect().execution_options(isolation_level="AUTOCOMMIT") as conn:
                conn.execute(text(f"CREATE DATABASE {db_name}"))
            logger.info(f"Database '{db_name}' created successfully")
        else:
            logger.info(f"Database '{db_name}' already exists")
    except Exception as e:
        logger.error(f"Error checking/creating database: {e}")
        raise
    finally:
        temp_engine.dispose()

def create_tables():
    """Create all tables defined in the models"""
    logger.info("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created")

def init_pgvector():
    """Initialize pgvector extension - now made optional"""
    logger.info("Checking pgvector extension...")
    try:
        # Thử kết nối với URL mà có thể có quyền superuser cao hơn
        admin_url = os.environ.get("POSTGRES_ADMIN_URL", settings.DATABASE_URL)
        admin_engine = create_engine(admin_url)
        
        with admin_engine.connect() as conn:
            # Check if pgvector extension exists
            result = conn.execute(text("SELECT 1 FROM pg_extension WHERE extname = 'vector'"))
            exists = result.scalar() is not None
            
            if not exists:
                try:
                    # Try to create the extension
                    conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
                    conn.commit()
                    logger.info("Created pgvector extension")
                except Exception as e:
                    # Handle permission error gracefully
                    logger.warning(f"Could not create pgvector extension (insufficient privileges): {e}")
                    logger.warning("Vector similarity search features will be disabled")
                    logger.warning("To enable these features, run as superuser: CREATE EXTENSION IF NOT EXISTS vector;")
                    return False
            else:
                logger.info("pgvector extension already exists")
            return True
    except Exception as e:
        logger.warning(f"Error checking pgvector: {e}")
        logger.warning("Vector similarity search features will be disabled")
        return False

def init_sample_data():
    """Initialize sample data for testing"""
    # This function could be expanded to add sample movies, users, etc.
    logger.info("Sample data initialization skipped")

def verify_tables():
    """Verify all required tables exist"""
    from sqlalchemy import inspect
    
    inspector = inspect(engine)
    existing_tables = inspector.get_table_names()
    required_tables = ['movies', 'genres', 'actors', 'users', 'movie_reviews',
                      'view_history', 'search_history', 'watch_later', 
                      'favorites', 'user_preferences', 'friends',
                      'shared_recommendations']
    
    missing_tables = [table for table in required_tables if table not in existing_tables]
    
    if missing_tables:
        logger.warning(f"Missing tables: {', '.join(missing_tables)}")
        logger.info("Creating missing tables...")
        Base.metadata.create_all(bind=engine)
        logger.info("Missing tables created")
    else:
        logger.info("All required tables exist")

def initialize_database():
    """Full database initialization"""
    try:
        # First create the database if it doesn't exist
        create_database()
        
        # Then create tables
        create_tables()
        
        # Verify all required tables exist
        verify_tables()
        
        # Try to initialize pgvector extension (but continue even if it fails)
        pgvector_available = init_pgvector()
        if not pgvector_available:
            logger.warning("Continuing without vector search capabilities")
            
        # Initialize sample data
        init_sample_data()
        
        logger.info("Database initialization completed")
        return True
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        return False

if __name__ == "__main__":
    initialize_database()
