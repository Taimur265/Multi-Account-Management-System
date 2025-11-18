from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

class MessageBase(BaseModel):
    platform: str
    direction: str
    content: str
    subject: Optional[str] = None

class MessageCreate(MessageBase):
    account_id: int
    recipient: Optional[str] = None
    html_content: Optional[str] = None
    attachments: List[Dict[str, Any]] = []

class MessageResponse(MessageBase):
    id: int
    account_id: int
    conversation_id: Optional[int]
    platform_message_id: Optional[str]
    sender_name: Optional[str]
    sender_email: Optional[str]
    sender_avatar: Optional[str]
    recipient: Optional[str]
    html_content: Optional[str]
    attachments: List[Dict[str, Any]]
    metadata: Dict[str, Any]
    is_read: bool
    is_starred: bool
    is_archived: bool
    sent_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True

class ConversationResponse(BaseModel):
    id: int
    account_id: int
    platform: str
    participant_name: Optional[str]
    participant_avatar: Optional[str]
    subject: Optional[str]
    status: str
    priority: str
    assigned_to: Optional[int]
    labels: List[str]
    last_message_at: Optional[datetime]
    created_at: datetime
    messages: List[MessageResponse] = []

    class Config:
        from_attributes = True

class MessageFilter(BaseModel):
    account_ids: Optional[List[int]] = None
    platforms: Optional[List[str]] = None
    is_read: Optional[bool] = None
    is_starred: Optional[bool] = None
    search: Optional[str] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
