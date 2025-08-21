from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from pydantic import BaseModel
from typing import Optional
import logging

from ..config.settings import settings
from ..database.connection import get_db
from ..database.crud import get_user_by_id

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# OAuth2 scheme for token extraction
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token", auto_error=False)

class TokenData(BaseModel):
    user_id: Optional[int] = None

async def get_current_user(token: str = Depends(oauth2_scheme), db = Depends(get_db)):
    """
    Get current user from JWT token
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    # Allow anonymous access if no token
    if token is None:
        return None
    
    try:
        # Decode token
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            return None
        
        token_data = TokenData(user_id=int(user_id))
    except JWTError as e:
        logger.error(f"JWT error: {e}")
        raise credentials_exception
    
    # Get user from database
    user = get_user_by_id(db, user_id=token_data.user_id)
    if user is None:
        raise credentials_exception
        
    return user

async def get_current_active_user(current_user = Depends(get_current_user)):
    """
    Get current active user (if authenticated)
    """
    if current_user is None:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    return current_user

async def get_optional_user(current_user = Depends(get_current_user)):
    """
    Get current user if authenticated, otherwise None
    """
    return current_user
