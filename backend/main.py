import logging
import uvicorn
import os
import sys
import socket
from pathlib import Path

# Add the project root to the Python path to resolve imports
project_root = Path(__file__).resolve().parent.parent
sys.path.append(str(project_root))

# Configure logging
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/app.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

try:
    # Now import from backend after adding to path
    from backend.api.main import app
    from backend.database.connection import init_db
    from backend.config.settings import settings
except ImportError as e:
    logger.critical(f"Failed to import required modules: {e}")
    sys.exit(1)

def init():
    """Initialize the application"""
    try:
        logger.info("Initializing database...")
        init_db()
        logger.info("Database initialization completed")
    except Exception as e:
        logger.critical(f"Database initialization failed: {e}")
        sys.exit(1)

def is_port_in_use(port):
    """Check if a port is already in use"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('localhost', port)) == 0

def find_available_port(start_port=8000, max_attempts=3):
    """Find an available port starting from start_port"""
    port = start_port
    attempts = 0
    
    while is_port_in_use(port) and attempts < max_attempts:
        logger.warning(f"Port {port} is already in use. Trying port {port+1}...")
        port += 1
        attempts += 1
    
    if attempts == max_attempts and is_port_in_use(port):
        logger.error(f"Could not find an available port after {max_attempts} attempts.")
        return None
    
    return port

if __name__ == "__main__":
    # Initialize application
    init()
    
    # Determine port to use
    port = settings.PORT or 8000
    
    # Check if port is in use and find an available one if needed
    if is_port_in_use(port):
        logger.warning(f"Default port {port} is already in use, trying to find another port")
        port = find_available_port(port)
        if port is None:
            logger.critical("Could not find an available port. Exiting.")
            sys.exit(1)
    
    logger.info(f"Starting API server on port {port}...")
    
    # Start the server
    try:
        uvicorn.run(
            "backend.api.main:app", 
            host="0.0.0.0", 
            port=port,
            reload=settings.DEBUG,
            log_level="info"
        )
    except Exception as e:
        logger.critical(f"Server failed to start: {e}")
        sys.exit(1)
