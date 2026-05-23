"""
Pydantic schemas for user authentication endpoints.
"""
from pydantic import BaseModel, Field, EmailStr
from typing import Optional
from datetime import datetime


class UserRegister(BaseModel):
    """Registration request body."""
    name: str = Field(..., min_length=2, max_length=100)
    phone: str = Field(..., min_length=10, max_length=20)
    email: Optional[str] = None
    password: str = Field(..., min_length=6)
    location: Optional[str] = None
    farm_size_acres: Optional[float] = None


class UserUpdate(BaseModel):
    """Profile update request body."""
    name: Optional[str] = Field(None, min_length=2, max_length=100)
    email: Optional[str] = None
    location: Optional[str] = None
    farm_size_acres: Optional[float] = None
    preferred_language: Optional[str] = None


class UserLogin(BaseModel):
    """Login request body."""
    phone: str
    password: str


class TokenResponse(BaseModel):
    """JWT token response."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    """Refresh token request."""
    refresh_token: str


class UserProfile(BaseModel):
    """User profile response."""
    id: str
    name: str
    phone: str
    email: Optional[str] = None
    location: Optional[str] = None
    farm_size_acres: Optional[float] = None
    preferred_language: str = "en"
    created_at: datetime
    is_active: bool

    model_config = {"from_attributes": True}


class LedgerEntry(BaseModel):
    """Farm ledger entry."""
    entry_type: str = Field(..., pattern="^(income|expense)$")
    amount: float = Field(..., gt=0)
    crop: Optional[str] = None
    description: Optional[str] = None
    entry_date: str


class LedgerEntryResponse(BaseModel):
    """Ledger entry response."""
    id: str
    entry_type: str
    amount: float
    crop: Optional[str] = None
    description: Optional[str] = None
    entry_date: str
    created_at: datetime

    model_config = {"from_attributes": True}
