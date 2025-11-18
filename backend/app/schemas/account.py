from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

class AccountBase(BaseModel):
    name: str
    description: Optional[str] = None
    website: Optional[str] = None
    industry: Optional[str] = None
    timezone: str = "UTC"

class AccountCreate(AccountBase):
    slug: str

class AccountUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    logo_url: Optional[str] = None
    website: Optional[str] = None
    industry: Optional[str] = None
    timezone: Optional[str] = None
    settings: Optional[Dict[str, Any]] = None

class ConnectedPlatformCreate(BaseModel):
    platform: str
    access_token: str
    refresh_token: Optional[str] = None
    token_expires_at: Optional[datetime] = None
    scopes: List[str] = []

class ConnectedPlatformResponse(BaseModel):
    id: int
    platform: str
    platform_account_id: Optional[str]
    platform_account_name: Optional[str]
    is_active: bool
    last_synced_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True

class AccountMemberResponse(BaseModel):
    id: int
    user_id: int
    role: str
    is_active: bool
    joined_at: Optional[datetime]

    class Config:
        from_attributes = True

class AccountResponse(AccountBase):
    id: int
    slug: str
    logo_url: Optional[str]
    is_active: bool
    owner_id: int
    settings: Dict[str, Any] = {}
    created_at: datetime
    updated_at: datetime
    connected_platforms: List[ConnectedPlatformResponse] = []
    members: List[AccountMemberResponse] = []

    class Config:
        from_attributes = True

class AccountMemberCreate(BaseModel):
    user_id: int
    role: str = "member"
    permissions: List[str] = []
