import logging
from typing import List, Dict, Any, Optional
import re
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def parse_year_from_date(date_str: Optional[str]) -> Optional[int]:
    """
    Extract the year from a date string.
    
    Args:
        date_str: Date string (e.g., "2022-05-23")
        
    Returns:
        Year as integer, or None if invalid
    """
    if not date_str:
        return None
        
    try:
        # Try to parse as ISO date
        match = re.match(r'(\d{4})-\d{2}-\d{2}', date_str)
        if match:
            return int(match.group(1))
            
        # Try to parse as year only
        if re.match(r'^\d{4}$', date_str):
            return int(date_str)
            
        # Try to parse using datetime
        date_obj = datetime.strptime(date_str, '%Y-%m-%d')
        return date_obj.year
        
    except Exception as e:
        logger.error(f"Error parsing year from date '{date_str}': {e}")
        return None

def clean_text(text: str) -> str:
    """
    Clean text by removing HTML tags, excess whitespace, etc.
    
    Args:
        text: Text to clean
        
    Returns:
        Cleaned text
    """
    if not text:
        return ""
        
    try:
        # Remove HTML tags
        clean = re.sub(r'<[^>]*>', '', text)
        
        # Remove excess whitespace
        clean = re.sub(r'\s+', ' ', clean)
        
        # Remove leading/trailing whitespace
        clean = clean.strip()
        
        return clean
        
    except Exception as e:
        logger.error(f"Error cleaning text: {e}")
        return text

def truncate_text(text: str, max_length: int = 200) -> str:
    """
    Truncate text to a maximum length.
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        
    Returns:
        Truncated text with ellipsis if needed
    """
    if not text:
        return ""
        
    try:
        if len(text) <= max_length:
            return text
            
        # Truncate at the last space before max_length
        truncated = text[:max_length]
        last_space = truncated.rfind(' ')
        
        if last_space > 0:
            truncated = truncated[:last_space]
            
        return truncated + "..."
        
    except Exception as e:
        logger.error(f"Error truncating text: {e}")
        return text[:max_length] + "..." if len(text) > max_length else text
