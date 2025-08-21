from sqlalchemy.orm import Session
from contextlib import contextmanager
from typing import Generator, Optional
import subprocess
import os
import datetime
import logging

# Configure logging
logger = logging.getLogger(__name__)

@contextmanager
def safe_session_scope(db: Session) -> Generator[Session, None, None]:
    """
    Provide a session scope that safely handles existing transactions.
    If a transaction is already in progress, it will use the existing session.
    Otherwise, it will create a new transaction scope.
    
    Args:
        db: SQLAlchemy Session object
        
    Yields:
        The session to use for operations
    """
    in_transaction = db.in_transaction()
    
    try:
        if not in_transaction:
            with db.begin():
                yield db
        else:
            yield db
    except Exception as e:
        if not in_transaction:  # Only rollback if we started the transaction
            db.rollback()
        raise

def backup_database() -> Optional[str]:
    """
    Create a backup of the database using pg_dump (PostgreSQL) or similar tool
    
    Returns:
        Path to the backup file or None if backup failed
    """
    try:
        # Get database URL from environment or settings
        from ..config.settings import settings
        db_url = settings.DATABASE_URL
        
        # Parse database URL
        if "://" in db_url:
            # Format is postgresql://user:pass@host:port/dbname
            parts = db_url.split("://", 1)[1].split("/")
            dbname = parts[-1].split("?")[0]  # Remove query params if any
            auth_host = parts[0].split("@")
            if len(auth_host) > 1:
                host_port = auth_host[1].split(":")
                host = host_port[0]
                port = host_port[1] if len(host_port) > 1 else "5432"
                auth = auth_host[0].split(":")
                user = auth[0]
                password = auth[1] if len(auth) > 1 else ""
            else:
                host = auth_host[0]
                port = "5432"
                user = ""
                password = ""
        else:
            # Simple format, assume local db
            dbname = db_url
            host = "localhost"
            port = "5432"
            user = ""
            password = ""
        
        # Create backup directory if it doesn't exist
        backup_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "backups", "database")
        os.makedirs(backup_dir, exist_ok=True)
        
        # Create backup filename with timestamp
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_filename = f"{dbname}_{timestamp}.sql"
        backup_path = os.path.join(backup_dir, backup_filename)
        
        # Build pg_dump command
        cmd = ["pg_dump"]
        
        if user:
            cmd.extend(["-U", user])
            
        if host:
            cmd.extend(["-h", host])
            
        if port:
            cmd.extend(["-p", port])
            
        cmd.extend(["-f", backup_path, dbname])
        
        # Set PGPASSWORD environment variable if password is provided
        env = os.environ.copy()
        if password:
            env["PGPASSWORD"] = password
            
        # Execute pg_dump
        logger.info(f"Backing up database to {backup_path}")
        subprocess.run(cmd, env=env, check=True)
        
        return backup_path
    except Exception as e:
        logger.error(f"Error backing up database: {e}")
        return None
