from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

class AssetBase(BaseModel):
    name: str
    description: Optional[str] = None
    file_type: str
    is_public: bool = False

class AssetCreate(AssetBase):
    account_id: int
    folder_id: Optional[int] = None
    mime_type: Optional[str] = None
    file_size: Optional[int] = None
    file_url: str
    thumbnail_url: Optional[str] = None
    dimensions: Optional[Dict[str, int]] = None
    duration: Optional[int] = None
    metadata: Dict[str, Any] = {}
    tag_ids: List[int] = []

class AssetUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    folder_id: Optional[int] = None
    is_public: Optional[bool] = None
    tag_ids: Optional[List[int]] = None

class AssetTagResponse(BaseModel):
    id: int
    name: str
    color: Optional[str]

    class Config:
        from_attributes = True

class AssetResponse(AssetBase):
    id: int
    account_id: int
    folder_id: Optional[int]
    mime_type: Optional[str]
    file_size: Optional[int]
    file_url: str
    thumbnail_url: Optional[str]
    dimensions: Optional[Dict[str, int]]
    duration: Optional[int]
    metadata: Dict[str, Any]
    uploaded_by: Optional[int]
    usage_count: int
    created_at: datetime
    updated_at: datetime
    tags: List[AssetTagResponse] = []

    class Config:
        from_attributes = True

class AssetFolderCreate(BaseModel):
    account_id: int
    parent_id: Optional[int] = None
    name: str
    color: Optional[str] = None

class AssetFolderResponse(BaseModel):
    id: int
    account_id: int
    parent_id: Optional[int]
    name: str
    color: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class AssetFilter(BaseModel):
    account_ids: Optional[List[int]] = None
    folder_id: Optional[int] = None
    file_types: Optional[List[str]] = None
    tag_ids: Optional[List[int]] = None
    search: Optional[str] = None
