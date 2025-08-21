"""Migration script to add watch_progress column to view_history table"""
from sqlalchemy import create_engine, text
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
from backend.config.settings import settings

def add_watch_progress_column():
    """Add watch_progress column to view_history table"""
    engine = create_engine(settings.DATABASE_URL)
    with engine.connect() as conn:
        # Check if column exists
        result = conn.execute(text(
            "SELECT column_name FROM information_schema.columns "
            "WHERE table_name = 'view_history' AND column_name = 'watch_progress'"
        ))
        column_exists = result.fetchone() is not None
        
        if not column_exists:
            conn.execute(text(
                "ALTER TABLE view_history "
                "ADD COLUMN watch_progress FLOAT DEFAULT 0.0"
            ))
            conn.execute(text("COMMIT"))
            print("Added watch_progress column to view_history table")
        else:
            print("watch_progress column already exists in view_history table")

if __name__ == "__main__":
    add_watch_progress_column()
