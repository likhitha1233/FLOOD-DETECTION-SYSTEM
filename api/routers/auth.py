from datetime import timedelta
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from .. import models, schemas
from ..core import security
from ..core.config import settings
from ..database import get_db
from ..schemas.auth import (
    Token, UserLogin, UserCreate, UserResponse, 
    RefreshTokenRequest, PasswordResetRequest, PasswordResetConfirm
)

router = APIRouter(tags=["authentication"])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(
    user_in: UserCreate,
    db: Session = Depends(get_db)
) -> Any:
    """
    Register a new user.
    
    - **email**: User's email (must be unique)
    - **password**: Password (min 8 chars, must contain uppercase, lowercase, and number)
    - **full_name**: User's full name (optional)
    """
    # Check if user already exists
    db_user = db.query(models.User).filter(models.User.email == user_in.email).first()
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new user
    hashed_password = security.get_password_hash(user_in.password)
    db_user = models.User(
        email=user_in.email,
        hashed_password=hashed_password,
        full_name=user_in.full_name,
        role=models.UserRole.USER
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user

@router.post("/login", response_model=Token)
async def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
) -> Any:
    """
    OAuth2 compatible token login, get an access token for future requests.
    
    - **username**: Your email
    - **password**: Your password
    """
    # Verify user credentials
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if not user or not security.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    
    # Create tokens
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = security.create_access_token(
        data={"sub": str(user.id)},
        expires_delta=access_token_expires
    )
    refresh_token = security.create_refresh_token(
        data={"sub": str(user.id)}
    )
    
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }

@router.post("/refresh", response_model=Token)
async def refresh_token(
    refresh_request: RefreshTokenRequest,
    db: Session = Depends(get_db)
) -> Any:
    """
    Refresh access token using refresh token.
    
    - **refresh_token**: Valid refresh token
    """
    try:
        payload = security.jwt.decode(
            refresh_request.refresh_token,
            settings.SECRET_KEY,
            algorithms=[security.ALGORITHM]
        )
        
        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type"
            )
            
        user_id = int(payload.get("sub"))
        user = db.query(models.User).filter(models.User.id == user_id).first()
        
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid user"
            )
            
        # Create new access token
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = security.create_access_token(
            data={"sub": str(user.id)},
            expires_delta=access_token_expires
        )
        
        return {
            "access_token": access_token,
            "refresh_token": refresh_request.refresh_token,
            "token_type": "bearer"
        }
        
    except security.JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )

@router.post("/password-reset-request")
asdef request_password_reset(
    email_data: PasswordResetRequest,
    db: Session = Depends(get_db)
) -> dict:
    """
    Request a password reset.
    
    - **email**: User's email address
    """
    user = db.query(models.User).filter(models.User.email == email_data.email).first()
    if user:
        # In a real app, send an email with a password reset link
        # For now, we'll just return a success message
        pass
        
    # Always return success to prevent email enumeration
    return {"message": "If your email is registered, you will receive a password reset link"}

@router.post("/password-reset")
asdef reset_password(
    reset_data: PasswordResetConfirm,
    db: Session = Depends(get_db)
) -> dict:
    """
    Reset user's password using a valid token.
    
    - **token**: Password reset token
    - **new_password**: New password (min 8 chars, must contain uppercase, lowercase, and number)
    """
    try:
        # In a real app, verify the reset token
        # For now, we'll assume the token is valid and update the password
        # In a real implementation, you would decode the token to get the user ID
        # and check if it's valid and not expired
        
        # This is a placeholder - in a real app, you would:
        # 1. Verify the token
        # 2. Get the user ID from the token
        # 3. Update the user's password
        
        # For now, we'll just return a success message
        return {"message": "Password has been reset successfully"}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired token"
        )
