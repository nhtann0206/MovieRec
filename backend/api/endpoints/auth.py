from fastapi import APIRouter, Depends, HTTPException, status, Body
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta
from typing import Any

from ...database.connection import get_db
from ...database.crud import get_user_by_email, create_user, get_user_by_username
from ...utils.security import verify_password, create_access_token
from ...config.settings import settings
from ..models.schema import Token, UserResponse, UserCreate, PasswordReset

import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/token", response_model=Token)
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
) -> Any:
    """
    OAuth2 compatible token login, get an access token for future requests
    
    - **username**: Email address of the user (uses username field for OAuth2 compatibility)
    - **password**: User password
    
    Returns an access token and the user profile data
    """
    user = get_user_by_email(db, email=form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.user_id)}, expires_delta=access_token_expires
    )
    
    # Return token and user data
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "user_id": user.user_id,
            "email": user.email,
            "username": user.username,
            "created_at": user.created_at
        }
    }

@router.post("/register", response_model=UserResponse, status_code=201)
async def register_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    """Register a new user with improved error handling"""
    try:
        # Check if user with this email already exists
        existing_user = get_user_by_email(db, email=user_data.email)
        if existing_user:
            logger.warning(f"Registration failed: Email already exists: {user_data.email}")
            raise HTTPException(
                status_code=400,
                detail="Email already registered"
            )
        
        # Check if username is taken
        existing_username = get_user_by_username(db, username=user_data.username)
        if existing_username:
            logger.warning(f"Registration failed: Username already exists: {user_data.username}")
            raise HTTPException(
                status_code=400,
                detail="Username already taken"
            )
        
        # Create new user
        new_user = create_user(db=db, user=user_data)
        if not new_user:
            logger.error(f"Failed to create user: {user_data.username}")
            raise HTTPException(
                status_code=500,
                detail="Failed to create account due to database error"
            )
            
        logger.info(f"User registered successfully: {new_user.username} (ID: {new_user.user_id})")
        return new_user
        
    except HTTPException:
        # Re-raise HTTP exceptions to keep their status codes and details
        raise
    except Exception as e:
        logger.error(f"Unexpected error during registration: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred during registration"
        )

@router.post("/password-reset-request")
async def request_password_reset(
    email: str = Body(..., embed=True),
    db: Session = Depends(get_db)
) -> Any:
    """
    Request a password reset link (demo implementation)
    
    - **email**: Registered email address
    
    In a production system, this would send an email with a reset link.
    For this demo, it just acknowledges the request.
    """
    # Check if user exists
    user = get_user_by_email(db, email=email)
    if not user:
        # Don't reveal if email exists or not (security best practice)
        return {"message": "If your email is registered, you will receive a reset link"}
    
    # In a real implementation, generate a reset token and send email
    # For demo purposes, just return success message
    return {"message": "If your email is registered, you will receive a reset link"}
    
@router.post("/password-reset")
async def reset_password(
    reset_data: PasswordReset = Body(...),
    db: Session = Depends(get_db)
) -> Any:
    """
    Reset user password with token (demo implementation)
    
    - **token**: Password reset token (would be emailed in production)
    - **new_password**: New password to set
    
    In a production system, this would verify the token and update the password.
    """
    # In a real implementation, verify the reset token and update password
    # For demo purposes, just return success message
    return {"message": "Password has been reset successfully"}