from fastapi import APIRouter
from typing import Dict
import logging
from datetime import datetime
import platform
import sys
import os

router = APIRouter()
logger = logging.getLogger(__name__)

@router.get("/")
async def health_check() -> Dict[str, str]:
    """Simple health check endpoint"""
    logger.info("Health check endpoint called")
    return {"status": "ok"}

@router.get("/debug")
async def debug_info() -> Dict:
    """Return system and debug information"""
    logger.info("Debug endpoint called")
    try:
        # Get system info
        system_info = {
            "python_version": sys.version,
            "platform": platform.platform(),
            "time": datetime.now().isoformat(),
            "environment": os.environ.get("ENVIRONMENT", "development"),
        }
        
        # Get application info
        app_info = {
            "api_version": "1.0",
            "database_connected": True,  # This should be checked dynamically
        }
        
        return {
            "status": "ok",
            "system": system_info,
            "application": app_info
        }
    except Exception as e:
        logger.error(f"Error in debug endpoint: {e}")
        return {"status": "error", "message": str(e)}
